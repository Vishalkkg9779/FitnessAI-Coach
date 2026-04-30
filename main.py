import os
import warnings
import logging

# Suppress TensorFlow, oneDNN, and absl warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'
warnings.filterwarnings('ignore')
logging.getLogger('absl').setLevel(logging.ERROR)

import streamlit as st
import cv2
import tempfile
import ExerciseAiTrainer as exercise
from chatbot import chat_ui
import time
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def main():
    # Set configuration for the theme before any other Streamlit command
    st.set_page_config(page_title='Fitness AI Coach', layout='centered')
    
    # Custom CSS for modern, premium design
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        /* Background gradient for the whole app */
        .stApp {
            background: linear-gradient(135deg, #0f172a 0%, #1e1e24 100%);
            color: #ffffff;
        }

        /* Glassmorphism for Metric Cards - Made darker for contrast */
        div[data-testid="stMetric"] {
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
            border: 1px solid rgba(0, 255, 170, 0.3);
            border-radius: 15px;
            padding: 20px;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            text-align: center;
        }

        div[data-testid="stMetric"]:hover {
            transform: translateY(-5px);
            box-shadow: 0 12px 40px 0 rgba(0, 255, 170, 0.4);
            border: 1px solid rgba(0, 255, 170, 0.8);
        }

        div[data-testid="stMetricValue"] {
            color: #00ffaa !important;
            font-size: 2.5rem !important;
            font-weight: 800 !important;
            text-shadow: 0 2px 5px rgba(0, 0, 0, 0.8);
        }

        div[data-testid="stMetricLabel"] {
            color: #f8fafc !important;
            font-size: 1.2rem !important;
            font-weight: 700 !important;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        /* Headers styling - Removed transparent gradient for readability */
        h1, h2, h3, h4, h5, h6 {
            color: #ffffff !important;
            font-weight: 800 !important;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.8);
            border-bottom: 2px solid #00ffaa;
            padding-bottom: 5px;
            margin-bottom: 15px;
        }

        /* Sidebar styling - Darker for text contrast */
        [data-testid="stSidebar"] {
            background-color: rgba(10, 15, 30, 0.98);
            border-right: 1px solid rgba(255, 255, 255, 0.2);
        }

        /* Buttons - High contrast black text on bright gradient */
        .stButton > button {
            background: linear-gradient(90deg, #00b8ff 0%, #00ffaa 100%);
            color: #000000 !important;
            font-weight: 900 !important;
            border: none;
            border-radius: 25px;
            padding: 10px 25px;
            box-shadow: 0 4px 15px rgba(0, 255, 170, 0.5);
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 1px;
            width: 100%;
            font-size: 1.1rem !important;
        }

        .stButton > button:hover {
            transform: scale(1.02);
            box-shadow: 0 6px 20px rgba(0, 255, 170, 0.8);
            background: linear-gradient(90deg, #00ffaa 0%, #00b8ff 100%);
            color: #000000 !important;
        }

        /* Dataframe customization */
        .stDataFrame {
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.5);
        }


        /* Info boxes */
        .stAlert {
            background: rgba(15, 23, 42, 0.9);
            border: 2px solid #00b8ff;
            color: #ffffff !important;
            backdrop-filter: blur(10px);
            border-radius: 10px;
            box-shadow: 0 4px 15px rgba(0, 184, 255, 0.2);
        }
        
        .stAlert p {
            color: #ffffff !important;
            font-weight: 600 !important;
            font-size: 1.1rem !important;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Define App Title and Structure
    st.title('🏋️‍♂️ Fitness AI Coach')
    
    st.sidebar.markdown('## 👤 User Profile')
    weight = st.sidebar.number_input('Weight (kg)', min_value=30.0, max_value=200.0, value=70.0)
    height = st.sidebar.number_input('Height (cm)', min_value=100.0, max_value=250.0, value=170.0)
    age = st.sidebar.number_input('Age', min_value=10, max_value=100, value=25)
    gender = st.sidebar.selectbox('Gender', ('Male', 'Female', 'Other'))

    # 5 Options: Dashboard, Video, WebCam, Auto Classify, chatbot
    options = st.sidebar.selectbox('Select Option', ('Dashboard', 'Video', 'WebCam', 'Auto Classify', 'chatbot'))

    if options == 'Dashboard':
        st.markdown('-------')
        st.title("📊 Fitness Tracking Dashboard")
        
        try:
            if not os.path.exists("workout_history.csv"):
                st.info("No workout data found yet. Start an exercise session to track your progress!")
            else:
                df = pd.read_csv("workout_history.csv")
                if df.empty:
                    st.info("No workout data found yet. Start an exercise session to track your progress!")
                else:
                    df['Date'] = pd.to_datetime(df['Date'], format='mixed')
                    
                    # Top level metrics
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Total Workouts", len(df))
                    col2.metric("Total Calories Burned", f"{df['Calories Burned'].sum():.2f} kcal")
                    col3.metric("Total Weight Loss", f"{df['Weight Loss Impact (kg)'].sum()*1000:.2f} g")
                    
                    st.markdown('-------')
                    
                    # Configure dark theme for matplotlib/seaborn to match Streamlit UI
                    import matplotlib as mpl
                    mpl.rcParams.update({
                        'text.color': 'white',
                        'axes.labelcolor': 'white',
                        'xtick.color': 'white',
                        'ytick.color': 'white',
                        'axes.facecolor': '#0f172a',
                        'figure.facecolor': '#0f172a',
                        'axes.edgecolor': '#334155',
                        'grid.color': '#334155'
                    })
                    sns.set_theme(style="darkgrid", rc={"axes.facecolor": "#0f172a", "figure.facecolor": "#0f172a", "grid.color": "#334155"})
                    
                    st.subheader("Visual Analytics")
                    
                    # Plot 1: Total Calories per Exercise
                    st.markdown("**Calories Burned per Exercise**")
                    fig, ax = plt.subplots(figsize=(10, 5))
                    sns.barplot(data=df, x='Exercise', y='Calories Burned', estimator=sum, errorbar=None, ax=ax, palette='cool')
                    ax.set_ylabel("Total Calories Burned")
                    st.pyplot(fig)
                    
                    # Plot 2: Workout Progress Over Time
                    st.markdown("**Workout Progress Over Time**")
                    fig2, ax2 = plt.subplots(figsize=(10, 5))
                    df_grouped = df.groupby(df['Date'].dt.date)['Calories Burned'].sum().reset_index()
                    sns.lineplot(data=df_grouped, x='Date', y='Calories Burned', marker='o', ax=ax2, color='#00ffaa', linewidth=3, markersize=8)
                    ax2.set_ylabel("Daily Calories Burned")
                    plt.xticks(rotation=45)
                    st.pyplot(fig2)
                    
                    # Dataframe View
                    st.subheader("Workout History")
                    st.dataframe(df.sort_values(by="Date", ascending=False), use_container_width=True)
                    
        except Exception as e:
            st.error(f"Could not load dashboard: {e}")

    if options == 'chatbot':
        st.markdown('-------')
        st.markdown("The chatbot can make mistakes. Check important info.")
        chat_ui()

    # Define Operations if Video Option is selected
    if options == 'Video':
        st.markdown('-------')

        st.write('## Upload your video and select the correct type of Exercise to count repetitions')
        st.write("")
        st.write('Please ensure you are clearly visible and facing the camera directly. This will help the AI accurately track your movements.')

        st.sidebar.markdown('-------')

        # User can select different types of exercise
        exercise_options = st.sidebar.selectbox(
            'Select Exercise', ('Bicept Curl', 'Push Up', 'Squat', 'Shoulder Press')
        )

        st.sidebar.markdown('-------')

        # User can upload a video:
        video_file_buffer = st.sidebar.file_uploader("Upload a video", type=["mp4", "mov", 'avi', 'asf', 'm4v'])
        
        if video_file_buffer is not None:
            # Save the uploaded video to a temporary file so OpenCV can read it
            tfflie = tempfile.NamedTemporaryFile(delete=False)
            tfflie.write(video_file_buffer.read())
            cap = cv2.VideoCapture(tfflie.name)

            # Visualize Video before analysis
            st.sidebar.text('Input Video')
            st.sidebar.video(tfflie.name)

            st.markdown('## Input Video')
            st.video(tfflie.name)
            st.markdown('-------')

            # Visualize Video after analysis (analysis based on the selected exercise)
            st.markdown(' ## Output Video')
            
            col1, col2, col3 = st.columns(3)
            reps_ph = col1.empty()
            cal_ph = col2.empty()
            wl_ph = col3.empty()
            metrics_placeholders = (reps_ph, cal_ph, wl_ph)
            
            if exercise_options == 'Bicept Curl':
                exer = exercise.Exercise()
                counter, stage_right, stage_left = 0, None, None
                exer.bicept_curl(cap, is_video=True, counter=counter, stage_right=stage_right, stage_left=stage_left, weight=weight, exercise_type='Bicept Curl', metrics_placeholders=metrics_placeholders)

            elif exercise_options == 'Push Up':
                st.write("The exercise needs to be filmed showing your left side or facing frontally")
                exer = exercise.Exercise()
                counter, stage = 0, None
                exer.push_up(cap, is_video=True, counter=counter, stage=stage, weight=weight, exercise_type='Push Up', metrics_placeholders=metrics_placeholders)

            elif exercise_options == 'Squat':
                exer = exercise.Exercise()
                counter, stage = 0, None
                exer.squat(cap, is_video=True, counter=counter, stage=stage, weight=weight, exercise_type='Squat', metrics_placeholders=metrics_placeholders)

            elif exercise_options == 'Shoulder Press':
                exer = exercise.Exercise()
                counter, stage = 0, None
                exer.shoulder_press(cap, is_video=True, counter=counter, stage=stage, weight=weight, exercise_type='Shoulder Press', metrics_placeholders=metrics_placeholders)
        else:
            st.info("👈 Please upload a video file from the sidebar to begin analysis.")
    
    # Added new section for Auto Classify
    elif options == 'Auto Classify':
        st.markdown('-------')
        st.write('Click button to start automatic exercise classification and repetition counting')
        st.markdown('-------')
        st.write("Please ensure you are clearly visible and facing the camera directly. This will help the AI accurately track your movements.")
        auto_classify_button = st.button('Start Auto Classification')

        if auto_classify_button:
            col1, col2, col3 = st.columns(3)
            reps_ph = col1.empty()
            cal_ph = col2.empty()
            wl_ph = col3.empty()
            metrics_placeholders = (reps_ph, cal_ph, wl_ph)
            time.sleep(2)
            exer = exercise.Exercise()
            exer.auto_classify_and_count(weight=weight, metrics_placeholders=metrics_placeholders)

    # Define Operation if webcam option is selected
    elif options == 'WebCam':
        st.markdown('-------')

        st.sidebar.markdown('-------')

        # User can select different exercises
        exercise_general = st.sidebar.selectbox(
            'Select Exercise', ('Bicept Curl', 'Push Up', 'Squat', 'Shoulder Press')
        )

        # New button for direct activation
        st.write(' Click button to start training')
        start_button = st.button('Start Exercise')

        if start_button:
            col1, col2, col3 = st.columns(3)
            reps_ph = col1.empty()
            cal_ph = col2.empty()
            wl_ph = col3.empty()
            metrics_placeholders = (reps_ph, cal_ph, wl_ph)
            time.sleep(2)  # Add a delay of 2 seconds
            ready = True
            # for each type of exercise call the method that analyze that exercise
            if exercise_general == 'Bicept Curl':
                while ready:
                    cap = cv2.VideoCapture(0)
                    exer = exercise.Exercise()
                    counter, stage_right, stage_left = 0, None, None
                    exer.bicept_curl(cap, counter=counter, stage_right=stage_right, stage_left=stage_left, weight=weight, exercise_type='Bicept Curl', metrics_placeholders=metrics_placeholders)
                    break

            elif exercise_general == 'Push Up':
                while ready:
                    cap = cv2.VideoCapture(0)
                    exer = exercise.Exercise()
                    counter, stage = 0, None
                    exer.push_up(cap, counter=counter, stage=stage, weight=weight, exercise_type='Push Up', metrics_placeholders=metrics_placeholders)
                    break

            elif exercise_general == 'Squat':
                while ready:
                    cap = cv2.VideoCapture(0)
                    exer = exercise.Exercise()
                    counter, stage = 0, None
                    exer.squat(cap, counter=counter, stage=stage, weight=weight, exercise_type='Squat', metrics_placeholders=metrics_placeholders)
                    break

            elif exercise_general == 'Shoulder Press':
                while ready:
                    cap = cv2.VideoCapture(0)
                    exer = exercise.Exercise()
                    counter, stage = 0, None
                    exer.shoulder_press(cap, counter=counter, stage=stage, weight=weight, exercise_type='Shoulder Press', metrics_placeholders=metrics_placeholders)
                    break

if __name__ == '__main__':
    # Removed the unused CSS loader function that caused missing file errors
    main()