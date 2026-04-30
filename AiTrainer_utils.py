import cv2
import time
import pandas as pd
import os
from datetime import datetime

def image_resize(image, width=None, height=None, inter=cv2.INTER_AREA):
    # initialize the dimensions of the image to be resized and
    # grab the image size
    dim = None
    (h, w) = image.shape[:2]

    # if both the width and height are None, then return the
    # original image
    if width is None and height is None:
        return image

    # check to see if the width is None
    if width is None:
        # calculate the ratio of the height and construct the
        # dimensions
        r = height / float(h)
        dim = (int(w * r), height)

    # otherwise, the height is None
    else:
        # calculate the ratio of the width and construct the
        # dimensions
        r = width / float(w)
        dim = (width, int(h * r))

    # resize the image
    resized = cv2.resize(image, dim, interpolation=inter)

    # return the resized image
    return resized


def visualize_fps(img, pTime = 0):
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime
    cv2.putText(img, str(int(fps)), (50, 100), cv2.FONT_HERSHEY_PLAIN, 5,
                (255, 0, 0), 5)

# function that find distance between two point
def distanceCalculate(p1, p2):
    """p1 and p2 in format (x1,y1) and (x2,y2) tuples"""
    dis = ((p2[0] - p1[0]) ** 2 + (p2[1] - p1[1]) ** 2) ** 0.5
    return dis

def calculate_calories(exercise_type, reps, weight_kg):
    # MET values for various exercises
    met_values = {
        'Push Up': 8.0,
        'push_up': 8.0,
        'Squat': 5.0,
        'squat': 5.0,
        'Bicept Curl': 3.0,
        'bicep_curl': 3.0,
        'Shoulder Press': 3.5,
        'shoulder_press': 3.5
    }
    
    # Assume average time per rep in minutes
    time_per_rep = {
        'Push Up': 2.0 / 60,
        'push_up': 2.0 / 60,
        'Squat': 3.0 / 60,
        'squat': 3.0 / 60,
        'Bicept Curl': 3.0 / 60,
        'bicep_curl': 3.0 / 60,
        'Shoulder Press': 3.0 / 60,
        'shoulder_press': 3.0 / 60
    }
    
    met = met_values.get(exercise_type, 4.0) # default to moderate exercise MET
    time_mins = time_per_rep.get(exercise_type, 3.0/60) * reps
    
    # Formula: Calories = (MET * weight in kg * 3.5) / 200 * time in minutes
    # Simplified per minute: Calories = MET * weight_kg * 0.0175 * time_mins
    calories = met * weight_kg * 0.0175 * time_mins
    return calories

def calculate_weight_loss(calories):
    # 7700 calories = approx 1 kg of fat
    kg_lost = calories / 7700
    return kg_lost

def save_workout_data(exercise_type, reps, calories, weight_loss):
    if reps <= 0:
        return
        
    file_path = "workout_history.csv"
    data = {
        "Date": [datetime.now().strftime("%Y-%m-%d")],
        "Exercise": [exercise_type],
        "Reps": [reps],
        "Calories Burned": [calories],
        "Weight Loss Impact (kg)": [weight_loss]
    }
    df = pd.DataFrame(data)
    
    if not os.path.isfile(file_path):
        df.to_csv(file_path, index=False)
    else:
        df.to_csv(file_path, mode='a', header=False, index=False)
