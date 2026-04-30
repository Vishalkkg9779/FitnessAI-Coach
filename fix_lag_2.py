import re

with open('ExerciseAiTrainer.py', 'r') as f:
    content = f.read()

# 1. auto_classify_and_count initialization
content = content.replace(
"""        update_interval = 0.1  # Throttling to 10 FPS to prevent Streamlit lag
        last_update_time = time.time()""",
"""        update_interval = 0.1  # Throttling to 10 FPS to prevent Streamlit lag
        last_update_time = time.time()
        last_total_reps = -1"""
)

# 2. auto_classify_and_count UI updates
old_metrics = """            if current_time - last_update_time >= update_interval:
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

new_metrics = """            if current_time - last_update_time >= update_interval:
                if metrics_placeholders:
                    reps_ph, cal_ph, wl_ph = metrics_placeholders
                    total_reps = sum(counters.values())
                    if total_reps != last_total_reps:
                        total_calories = 0
                        for ex, count in counters.items():
                            total_calories += calculate_calories(ex, count, weight)
                        weight_loss = calculate_weight_loss(total_calories)
                        reps_ph.metric("Total Repetitions", total_reps)
                        cal_ph.metric("Calories Burned", f"{total_calories:.2f} kcal")
                        wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")
                        last_total_reps = total_reps

                stframe.image(frame, channels='BGR', use_container_width=True)
                last_update_time = current_time"""
content = content.replace(old_metrics, new_metrics)


# 3. exercise_method Video initialization
old_vid_init = """            update_interval = 0.1  # Update display every 100ms

            while cap.isOpened():"""
new_vid_init = """            update_interval = 0.1  # Update display every 100ms
            last_counter = -1

            while cap.isOpened():"""
content = content.replace(old_vid_init, new_vid_init)

# 4. exercise_method Video UI updates
old_vid_metrics = """                            if metrics_placeholders:
                                reps_ph, cal_ph, wl_ph = metrics_placeholders
                                calories = calculate_calories(exercise_type, counter, weight)
                                weight_loss = calculate_weight_loss(calories)
                                reps_ph.metric("Repetitions", counter)
                                cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                                wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")"""
new_vid_metrics = """                            if metrics_placeholders and counter != last_counter:
                                reps_ph, cal_ph, wl_ph = metrics_placeholders
                                calories = calculate_calories(exercise_type, counter, weight)
                                weight_loss = calculate_weight_loss(calories)
                                reps_ph.metric("Repetitions", counter)
                                cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                                wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")
                                last_counter = counter"""
content = content.replace(old_vid_metrics, new_vid_metrics)


# 5. exercise_method Webcam initialization
old_web_init = """            update_interval = 0.1
            last_update_time = time.time()

            while cap.isOpened():"""
new_web_init = """            update_interval = 0.1
            last_update_time = time.time()
            last_counter = -1

            while cap.isOpened():"""
content = content.replace(old_web_init, new_web_init)


# 6. exercise_method Webcam UI updates
old_web_metrics = """                if current_time - last_update_time >= update_interval:
                    if metrics_placeholders:
                        reps_ph, cal_ph, wl_ph = metrics_placeholders
                        calories = calculate_calories(exercise_type, counter, weight)
                        weight_loss = calculate_weight_loss(calories)
                        reps_ph.metric("Repetitions", counter)
                        cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                        wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")

                    stframe.image(img, channels='BGR', use_container_width=True)"""
new_web_metrics = """                if current_time - last_update_time >= update_interval:
                    if metrics_placeholders and counter != last_counter:
                        reps_ph, cal_ph, wl_ph = metrics_placeholders
                        calories = calculate_calories(exercise_type, counter, weight)
                        weight_loss = calculate_weight_loss(calories)
                        reps_ph.metric("Repetitions", counter)
                        cal_ph.metric("Calories Burned", f"{calories:.2f} kcal")
                        wl_ph.metric("Weight Loss Impact", f"{weight_loss*1000:.2f} g")
                        last_counter = counter

                    stframe.image(img, channels='BGR', use_container_width=True)"""
content = content.replace(old_web_metrics, new_web_metrics)

with open('ExerciseAiTrainer.py', 'w') as f:
    f.write(content)

print("Done fixing metrics lag in ExerciseAiTrainer.py")
