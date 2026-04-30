import re

with open('ExerciseAiTrainer.py', 'r') as f:
    content = f.read()

# Fix 1: TF Memory Leak in predict()
content = content.replace(
    "prediction = self.lstm_model.predict(scaled_landmarks_window, verbose=0)",
    "prediction = self.lstm_model.predict_on_batch(scaled_landmarks_window)"
)

content = content.replace(
    "prediction = self.lstm_model(scaled_landmarks_window, training=False).numpy()",
    "prediction = self.lstm_model.predict_on_batch(scaled_landmarks_window)"
)


# Fix 2: Add time.sleep() to yield GIL and prevent Streamlit WebSocket freeze
old_end = """                stframe.image(frame, channels='BGR', use_container_width=True)
                last_update_time = current_time

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break"""
new_end = """                stframe.image(frame, channels='BGR', use_container_width=True)
                last_update_time = current_time

            # Crucial: sleep to yield GIL and allow Streamlit to process WebSocket messages
            time.sleep(0.01)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break"""
content = content.replace(old_end, new_end)


with open('ExerciseAiTrainer.py', 'w') as f:
    f.write(content)

print("Applied predict_on_batch and time.sleep to fix Streamlit freeze.")
