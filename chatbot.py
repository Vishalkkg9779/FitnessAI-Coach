import os
from dotenv import load_dotenv
import streamlit as st
from dataclasses import dataclass
import openai

# Load environment variables
load_dotenv()

@dataclass
class Message:
    origin: str
    message: str

def initialize_session_state():
    if "history" not in st.session_state:
        st.session_state.history = []
        
        # Add the system prompt so it acts like a trainer
        st.session_state.messages = [
            {"role": "system", "content": "You are a chatbot inserted in a web app that uses AI to classify and count the repetitions of home exercises. Act as an expert in fitness and respond to the user as their personal AI trainer."}
        ]

def on_click_callback():
    human_prompt = st.session_state.get('human_prompt', '')
    if human_prompt:
        # Add user message to state
        st.session_state.history.append(Message("human", human_prompt))
        st.session_state.messages.append({"role": "user", "content": human_prompt})
        
        # Set up the OpenAI API (pointing to Groq if you used the Groq key)
        api_key = os.getenv("GROQ_API_KEY") # Change to OPENAI_API_KEY if you bought one
        
        client = openai.OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1" # Delete this line if using real OpenAI
        )
        
        # Get AI Response
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant", # Change to "gpt-3.5-turbo" if using real OpenAI
            messages=st.session_state.messages,
            temperature=0
        )
        
        llm_response = response.choices[0].message.content
        
        # Add AI response to state
        st.session_state.history.append(Message("ai", llm_response))
        st.session_state.messages.append({"role": "assistant", "content": llm_response})

        # Clear input field
        st.session_state.human_prompt = ""

def chat_ui():
    initialize_session_state()
    st.title("Ask me anything about Fitness 🤖")

    # Custom CSS for Premium Chatbot
    custom_css = """
        <style>
            .chat-row {
                display: flex;
                width: 100%;
                margin-bottom: 15px;
            }
            .row-reverse {
                flex-direction: row-reverse;
            }
            .chat-bubble {
                padding: 12px 18px;
                border-radius: 15px;
                max-width: 85%;
                font-size: 15px;
                line-height: 1.5;
                word-wrap: break-word;
                white-space: pre-wrap;
                box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            }
            .user-bubble {
                background: linear-gradient(90deg, #00b8ff 0%, #00ffaa 100%);
                color: #000000;
                border-bottom-right-radius: 2px;
                font-weight: 500;
            }
            .ai-bubble {
                background-color: rgba(30, 41, 59, 0.9);
                border: 1px solid rgba(0, 255, 170, 0.3);
                color: #ffffff;
                border-bottom-left-radius: 2px;
            }
            .chat-container {
                width: 100%;
                padding: 10px 0;
            }
        </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)

    chat_placeholder = st.container()
    prompt_placeholder = st.form("chat-form", clear_on_submit=True)

    with chat_placeholder:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for chat in st.session_state.history:
            is_user = chat.origin == "human"
            row_class = "chat-row row-reverse" if is_user else "chat-row"
            bubble_class = "user-bubble" if is_user else "ai-bubble"
            st.markdown(f'<div class="{row_class}"><div class="chat-bubble {bubble_class}">{chat.message}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with prompt_placeholder:
        st.text_input("Message", placeholder="Type your message here...", key="human_prompt", label_visibility="collapsed")
        st.form_submit_button("Send Message", on_click=on_click_callback)

if __name__ == "__main__":
    chat_ui()