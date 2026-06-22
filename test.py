import sklearn
from sklearn.neighbors import KNeighborsClassifier

import cv2
import pickle
import numpy as np
import os
import csv
import time
from datetime import datetime

try:
    import win32com.client as wincl
    def speak(text: str):
        try:
            voice = wincl.Dispatch("SAPI.SpVoice")
            voice.Speak(text)
        except Exception:
            pass
except Exception:
    def speak(text: str):
        # no-op if pywin32 / SAPI not available
        return

video = cv2.VideoCapture(0)
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
facedetect = cv2.CascadeClassifier(cascade_path)
if facedetect.empty():
    raise IOError(f"Failed to load cascade at {cascade_path}")



with open("data/names.pkl","rb") as f:
    LABELS=pickle.load(f)
        
with open("data/faces_data.pkl","rb") as f:
    faces_data = pickle.load(f)
        
        
  

knn = KNeighborsClassifier(n_neighbors=5)
knn.fit(faces_data, LABELS)

COL_NAMES = ['NAME', 'DATE', 'TIME']


def ensure_attendance_file(date: str) -> str:
    os.makedirs('Attendance', exist_ok=True)
    attendance_file = os.path.join('Attendance', f'Attendance_{date}.csv')
    if not os.path.isfile(attendance_file):
        with open(attendance_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(COL_NAMES)
    return attendance_file


def record_attendance(name: str, date: str, timestamp: str) -> bool:
    attendance_file = ensure_attendance_file(date)
    with open(attendance_file, 'r', encoding='utf-8') as csvfile:
        reader = list(csv.reader(csvfile))
    existing_names = [row[0] for row in reader[1:] if row]
    if name in existing_names:
        return False
    with open(attendance_file, 'a', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([name, date, timestamp])
    return True


current_attendance = None

while True:
    ret,frame=video.read()
    if not ret:
        break

    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    faces=facedetect.detectMultiScale(gray,1.3,5)

    if len(faces) > 0:
        x,y,w,h = faces[0]
        crop_img=frame[y:y+h,x:x+w,:]
        resized_img=cv2.resize(crop_img,(50,50)).flatten().reshape(1,-1)
        output = knn.predict(resized_img)
        name = str(output[0])
        ts = time.time()
        date = datetime.fromtimestamp(ts).strftime('%d-%m-%y')
        timestamp = datetime.fromtimestamp(ts).strftime('%H:%M:%S')
        cv2.putText(frame, name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        current_attendance = (name, date, timestamp)
    else:
        current_attendance = None

    cv2.imshow("frame",frame)

    k=cv2.waitKey(1)
    if k==ord('o'):
        if current_attendance is None:
            speak('No face detected to record attendance')
        else:
            name, date, timestamp = current_attendance
            written = record_attendance(name, date, timestamp)
            if written:
                speak('Attendance taken')
            else:
                speak('Attendance already recorded')
        time.sleep(1)

    if k==ord('q') :
        break
    
video.release()
cv2.destroyAllWindows()

