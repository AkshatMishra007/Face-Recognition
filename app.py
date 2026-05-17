import os
import pickle
import cv2
import face_recognition
import json
import redis
from datetime import datetime, timedelta
import sys
import numpy as np
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


redis_url = os.getenv("REDIS_URL", "")
redis_token = os.getenv("REDIS_TOKEN", "")

if not redis_url or not redis_token:
    print("ERROR: REDIS_URL and REDIS_TOKEN environment variables must be set")
    print("Please set them before running the application")
    sys.exit(1)

r = redis.Redis.from_url(
    redis_url,
    password=redis_token,
    decode_responses=True
)


cap = cv2.VideoCapture(0)
background_image_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resources", "background.png")
backgroundImage = cv2.imread(background_image_path)

if backgroundImage is None:
    print(f"ERROR: Could not load background image from {background_image_path}")
    print("Using plain black background instead")
    backgroundImage = np.zeros((720, 1280, 3), dtype=np.uint8)
cap.set(3, 640)
cap.set(4, 480)



folderModesPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resources", "modes")
mode_files = sorted([f for f in os.listdir(folderModesPath) if f.endswith(('.png', '.jpg', '.jpeg'))])
imgmodeList = []

mode_mapping = {
    "Active": 0,           
    "Marked": 2,           
    "Already Marked": 3   
    }

for f in mode_files:
    mode_img = cv2.imread(os.path.join(folderModesPath, f))
    if mode_img is not None:
        cropped = mode_img[11:620, 11:402]
        imgmodeList.append(cropped)

encode_file_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "EncodeFile.p")
print("Loading Encode File...")
try:
    with open(encode_file_path, 'rb') as file:
        knownFaceEncodings, studentIds = pickle.load(file)
    print("Encode File Loaded Successfully")
except FileNotFoundError:
    print(f"ERROR: Encode file not found at {encode_file_path}")
    print("Please run encodeGenerator.py first to generate the encodings")
    sys.exit(1)

markedStudents = set()
try:
    existing_logs = r.lrange("attendance_log", 0, -1)
    for entry in existing_logs:
        try:
            data = json.loads(entry)
            markedStudents.add(data["id"])
        except:
            continue
    print(f"Loaded {len(markedStudents)} previously marked students")
except Exception as e:
    print(f"WARNING: Could not load existing logs from Redis: {e}")
    print("Starting with empty marked students set")


def mark_attendance(student_id):
    try:
        now = datetime.now()
        data = {
            "id": student_id,
            "date": now.strftime("%Y-%m-%d"),
            "time": now.strftime("%H:%M:%S"),
            "mode": "Marked"
        }
        r.rpush("attendance_log", json.dumps(data))
        markedStudents.add(student_id)
        print(f"✅ Marked: {student_id}")
    except Exception as e:
        print(f"ERROR: Failed to mark attendance for {student_id}: {e}")


last_mode = "Active"
last_mode_time = datetime.now()
MODE_DISPLAY_DURATION = timedelta(seconds=5)

while True:
    success, frame = cap.read()
    if not success:
        print("Failed to capture image")
        break

    frame = cv2.resize(frame, (640, 480))
    imgSmall = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
    imgSmall = cv2.cvtColor(imgSmall, cv2.COLOR_BGR2RGB)

    faceCurrentFrame = face_recognition.face_locations(imgSmall)
    encodeCurrentFrame = face_recognition.face_encodings(imgSmall, faceCurrentFrame)

    backgroundImage[162:162+480, 55:55+640] = frame
    now = datetime.now()

    show_mode = "Active"  

    if now - last_mode_time < MODE_DISPLAY_DURATION and last_mode != "Active":
        
        show_mode = last_mode
    else:
        
        if faceCurrentFrame:
            for encodeFace, faceLocation in zip(encodeCurrentFrame, faceCurrentFrame):
                matches = face_recognition.compare_faces(knownFaceEncodings, encodeFace)
                faceDistance = face_recognition.face_distance(knownFaceEncodings, encodeFace)
                matchesIndex = faceDistance.argmin()

                if matches[matchesIndex]:
                    student_id = studentIds[matchesIndex]

                    if student_id not in markedStudents:
                        mark_attendance(student_id)
                        last_mode = "Marked"
                    else:
                        last_mode = "Already Marked"

                    last_mode_time = now
                    show_mode = last_mode

                
                    y1, x2, y2, x1 = faceLocation
                    y1, x2, y2, x1 = y1*4, x2*4, y2*4, x1*4
                    cv2.rectangle(backgroundImage, (x1+55, y1+162), (x2+55, y2+162), (0, 255, 0), 2)
                break
        else:
            last_mode = "Active"
            last_mode_time = now
            show_mode = "Active"

    modeIndex = mode_mapping.get(show_mode, 0)
    if modeIndex < len(imgmodeList):
        backgroundImage[57:666, 820:1211] = imgmodeList[modeIndex]

    cv2.imshow('imageBackground', backgroundImage)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()