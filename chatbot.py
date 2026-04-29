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
        openai.api_key = api_key
        openai.api_base = "https://api.groq.com/openai/v1" # Delete this line if using real OpenAI
        
        # Get AI Response
        response = openai.ChatCompletion.create(
            model="llama3-8b-8192", # Change to "gpt-3.5-turbo" if using real OpenAI
            messages=st.session_state.messages,
            temperature=0
        )
        
        llm_response = response.choices[0].message["content"]
        
        # Add AI response to state
        st.session_state.history.append(Message("ai", llm_response))
        st.session_state.messages.append({"role": "assistant", "content": llm_response})

        # Clear input field
        st.session_state.human_prompt = ""

def chat_ui():
    initialize_session_state()
    st.title("Ask me anything about Fitness 🤖")

    # Custom CSS (I updated the margins to match your Rigya project 'Theory' pill style)
    custom_css = """
        <style>
            .chat-bubble {
                background-color: #f1f0f0;
                padding: 8px 16px;
                border-radius: 9999px; /* 'Theory' pill shape */
                margin-bottom: 10px;
                display: inline-block;
                word-wrap: break-word;
                max-width: 60%;
                color: black;
                font-size: 14px;
            }
            .user-bubble {
                background-color: #d0f0f0;
                float: right;
                clear: both;
            }
            .ai-bubble {
                background-color: #f0f0f0;
                float: left;
                clear: both;
            }
            .chat-container {
                overflow: hidden;
                width: 100%;
            }
        </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)

    chat_placeholder = st.container()
    prompt_placeholder = st.form("chat-form", clear_on_submit=True)

    with chat_placeholder:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for chat in st.session_state.history:
            bubble_class = "user-bubble" if chat.origin == "human" else "ai-bubble"
            st.markdown(f'<div class="chat-bubble {bubble_class}">{chat.message}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with prompt_placeholder:
        st.text_input("Chat", key="human_prompt")
        st.form_submit_button("Submit", on_click=on_click_callback)

if __name__ == "__main__":
    chat_ui()