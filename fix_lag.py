import re

with open('ExerciseAiTrainer.py', 'r') as f:
    content = f.read()

# 1. auto_classify_and_count definition
content = content.replace("def auto_classify_and_count(self):", "def auto_classify_and_count(self, weight=70.0, metrics_placeholders=None):")

# 2. auto_classify_and_count initialization
content = content.replace(
"""        detector = pm.posture_detector()
        pose = mp.solutions.pose.Pose()

        while True:
            ret, frame = cap.read()""",
"""        detector = pm.posture_detector()
        pose = mp.solutions.pose.Pose()

        update_interval = 0.1  # Throttling to 10 FPS to prevent Streamlit lag
        last_update_time = time.time()

        while True:
            current_time = time.time()
            ret, frame = cap.read()"""
)

# 3. auto_classify_and_count UI updates
old_metrics = """            exercise_name_map = {
                'push_up': 'Push-up',
                'squat': 'Squat',
                'bicep_curl': 'Curl',
                'shoulder_press': 'Press'
            }

            # Calculate the spacing for exercise repetitions display
            height, width, _ = frame.shape
            num_exercises = len(counters)
            vertical_spacing = height // (num_exercises + 1)

            # Draw black rectangles on the left and top side
            cv2.rectangle(frame, (0, 0), (120, height), (0, 0, 0), -1)
            cv2.rectangle(frame, (0, 0), (width, 30), (0, 0, 0), -1)

            # Display the frame with predicted exercise and repetition count
            short_name = exercise_name_map.get(current_prediction, current_prediction)
            text_size, _ = cv2.getTextSize(f"Exercise: {short_name}", cv2.FONT_HERSHEY_SIMPLEX, 1.5, 2)
            draw_styled_text(frame, f"Exercise: {short_name}", ((width - 290) // 2 + 100, 20))

            for idx, (exercise, count) in enumerate(counters.items()):
                short_name = exercise_name_map.get(exercise, exercise)
                draw_styled_text(frame, f"{short_name}: {count}", (10, (idx + 1) * vertical_spacing))

            stframe.image(frame, channels='BGR', use_column_width=True)"""

new_metrics = """            exercise_name_map = {
                'push_up': 'Push-up',
                'squat': 'Squat',
                'bicep_curl': 'Curl',
                'shoulder_press': 'Press'
            }

            # Calculate the spacing for exercise repetitions display
            height, width, _ = frame.shape
            num_exercises = len(counters)
            vertical_spacing = height // (num_exercises + 1)

            # Draw black rectangles on the left and top side
            cv2.rectangle(frame, (0, 0), (120, height), (0, 0, 0), -1)
            cv2.rectangle(frame, (0, 0), (width, 30), (0, 0, 0), -1)

            # Display the frame with predicted exercise and repetition count
            short_name = exercise_name_map.get(current_prediction, current_prediction)
            text_size, _ = cv2.getTextSize(f"Exercise: {short_name}", cv2.FONT_HERSHEY_SIMPLEX, 1.5, 2)
            draw_styled_text(frame, f"Exercise: {short_name}", ((width - 290) // 2 + 100, 20))

            for idx, (exercise, count) in enumerate(counters.items()):
                short_name = exercise_name_map.get(exercise, exercise)
                draw_styled_text(frame, f"{short_name}: {count}", (10, (idx + 1) * vertical_spacing))

            if current_time - last_update_time >= update_interval:
                if metrics_placeholders:
                    reps_ph, cal_ph, wl_ph = metrics_placeholders
                    total_reps = sum(counters.values())
                    total_calories = 0
                    for ex, count in counters.items():
                        total_calories += calculate_calories(ex, count, weight)
                    weight_loss = calculate_weight_loss(total_calories)
                    reps_ph.metric("Total Repetitions", total_reps)
                    cal_ph.metric("Calories Burned", f"{total_calories:.2f} kcal")
                    wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")

                stframe.image(frame, channels='BGR', use_container_width=True)
                last_update_time = current_time"""
content = content.replace(old_metrics, new_metrics)

# 4. auto_classify_and_count save data
old_end = """            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()"""
new_end = """            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        
        for ex, count in counters.items():
            if count > 0:
                calories = calculate_calories(ex, count, weight)
                weight_loss = calculate_weight_loss(calories)
                save_workout_data(ex, count, calories, weight_loss)"""
content = content.replace(old_end, new_end)

# 5. exercise_method definition
content = content.replace(
    "def exercise_method(self, cap, is_video, count_repetition_function, multi_stage=False, counter=0, stage=None, stage_right=None, stage_left=None):",
    "def exercise_method(self, cap, is_video, count_repetition_function, multi_stage=False, counter=0, stage=None, stage_right=None, stage_left=None, weight=70.0, exercise_type=None, metrics_placeholders=None):"
)
content = content.replace("def push_up(self, cap, is_video=False, counter=0, stage=None):", "def push_up(self, cap, is_video=False, counter=0, stage=None, weight=70.0, exercise_type='Push Up', metrics_placeholders=None):")
content = content.replace("self.exercise_method(cap, is_video, count_repetition_push_up, counter=counter, stage=stage)", "self.exercise_method(cap, is_video, count_repetition_push_up, counter=counter, stage=stage, weight=weight, exercise_type=exercise_type, metrics_placeholders=metrics_placeholders)")

content = content.replace("def squat(self, cap, is_video=False, counter=0, stage=None):", "def squat(self, cap, is_video=False, counter=0, stage=None, weight=70.0, exercise_type='Squat', metrics_placeholders=None):")
content = content.replace("self.exercise_method(cap, is_video, count_repetition_squat, counter=counter, stage=stage)", "self.exercise_method(cap, is_video, count_repetition_squat, counter=counter, stage=stage, weight=weight, exercise_type=exercise_type, metrics_placeholders=metrics_placeholders)")

content = content.replace("def bicept_curl(self, cap, is_video=False, counter=0, stage_right=None, stage_left=None):", "def bicept_curl(self, cap, is_video=False, counter=0, stage_right=None, stage_left=None, weight=70.0, exercise_type='Bicept Curl', metrics_placeholders=None):")
content = content.replace("self.exercise_method(cap, is_video, count_repetition_bicep_curl, multi_stage=True, counter=counter, stage_right=stage_right, stage_left=stage_left)", "self.exercise_method(cap, is_video, count_repetition_bicep_curl, multi_stage=True, counter=counter, stage_right=stage_right, stage_left=stage_left, weight=weight, exercise_type=exercise_type, metrics_placeholders=metrics_placeholders)")

content = content.replace("def shoulder_press(self, cap, is_video=False, counter=0, stage=None):", "def shoulder_press(self, cap, is_video=False, counter=0, stage=None, weight=70.0, exercise_type='Shoulder Press', metrics_placeholders=None):")
content = content.replace("self.exercise_method(cap, is_video, count_repetition_shoulder_press, counter=counter, stage=stage)", "self.exercise_method(cap, is_video, count_repetition_shoulder_press, counter=counter, stage=stage, weight=weight, exercise_type=exercise_type, metrics_placeholders=metrics_placeholders)")

# 6. exercise_method Video metrics logic
old_vid_metrics = """                            if self.are_hands_joined(landmark_list, stop=False, is_video=is_video):
                                return

                        self.repetitions_counter(img, counter)

                # Update display at regular intervals
                if current_time - last_update_time >= update_interval:
                    stframe.image(img, channels='BGR', use_column_width=True)
                    last_update_time = current_time"""
new_vid_metrics = """                            if self.are_hands_joined(landmark_list, stop=False, is_video=is_video):
                                return
                            
                            if metrics_placeholders:
                                reps_ph, cal_ph, wl_ph = metrics_placeholders
                                calories = calculate_calories(exercise_type, counter, weight)
                                weight_loss = calculate_weight_loss(calories)
                                reps_ph.metric("Repetitions", counter)
                                cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                                wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")

                        self.repetitions_counter(img, counter)

                # Update display at regular intervals
                if current_time - last_update_time >= update_interval:
                    stframe.image(img, channels='BGR', use_container_width=True)
                    last_update_time = current_time"""
content = content.replace(old_vid_metrics, new_vid_metrics)

# 7. exercise_method Video save data
old_vid_end = """            cap.release()
            cv2.destroyAllWindows()
        else:"""
new_vid_end = """            cap.release()
            cv2.destroyAllWindows()
            if counter > 0 and exercise_type is not None:
                calories = calculate_calories(exercise_type, counter, weight)
                weight_loss = calculate_weight_loss(calories)
                save_workout_data(exercise_type, counter, calories, weight_loss)
        else:"""
content = content.replace(old_vid_end, new_vid_end)

# 8. exercise_method Webcam initialization
old_web_init = """            stframe = st.empty()
            cap = cv2.VideoCapture(0)
            detector = pm.posture_detector()

            while cap.isOpened():
                ret, frame = cap.read()"""
new_web_init = """            stframe = st.empty()
            cap = cv2.VideoCapture(0)
            detector = pm.posture_detector()
            
            update_interval = 0.1
            last_update_time = time.time()

            while cap.isOpened():
                current_time = time.time()
                ret, frame = cap.read()"""
content = content.replace(old_web_init, new_web_init)

# 9. exercise_method Webcam UI updates
old_web_metrics = """                    if self.are_hands_joined(landmark_list, stop=False):
                        break

                self.repetitions_counter(img, counter)
                stframe.image(img, channels='BGR', use_column_width=True)"""
new_web_metrics = """                    if self.are_hands_joined(landmark_list, stop=False):
                        break

                self.repetitions_counter(img, counter)
                if current_time - last_update_time >= update_interval:
                    if metrics_placeholders:
                        reps_ph, cal_ph, wl_ph = metrics_placeholders
                        calories = calculate_calories(exercise_type, counter, weight)
                        weight_loss = calculate_weight_loss(calories)
                        reps_ph.metric("Repetitions", counter)
                        cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                        wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")

                    stframe.image(img, channels='BGR', use_container_width=True)
                    last_update_time = current_time"""
content = content.replace(old_web_metrics, new_web_metrics)

# 10. exercise_method Webcam save data
old_web_end = """                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()"""
new_web_end = """                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()
            if counter > 0 and exercise_type is not None:
                calories = calculate_calories(exercise_type, counter, weight)
                weight_loss = calculate_weight_loss(calories)
                save_workout_data(exercise_type, counter, calories, weight_loss)"""
content = content.replace(old_web_end, new_web_end)

with open('ExerciseAiTrainer.py', 'w') as f:
    f.write(content)

print("Done fixing ExerciseAiTrainer.py")
