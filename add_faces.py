import cv2
import pickle
import numpy as np
import os

video = cv2.VideoCapture(0)
cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
facedetect = cv2.CascadeClassifier(cascade_path)
if facedetect.empty():
    raise IOError(f"Failed to load cascade at {cascade_path}")

faces_data=[]

capture_interval = 1
max_faces = 100
frame_count = 0

name=input("Enter your name: ")

while True:
    ret,frame=video.read()
    if not ret:
        break

    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    faces=facedetect.detectMultiScale(gray,1.3,5)

    if len(faces) > 0:
        x,y,w,h = faces[0]
        crop_img=frame[y:y+h,x:x+w,:]
        resized_img=cv2.resize(crop_img,(50,50))
        if len(faces_data) < max_faces and frame_count % capture_interval == 0:
            faces_data.append(resized_img)
        cv2.rectangle(frame,(x,y),(x+w,y+h),(0,255,0),2)

    cv2.putText(frame,str(len(faces_data)),(50,50),cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,0),2)
    cv2.imshow("frame",frame)

    frame_count += 1
    k=cv2.waitKey(1)
    if k==ord('q') or len(faces_data)>=max_faces:
        break
    
video.release()
cv2.destroyAllWindows()

faces_data=np.asarray(faces_data)
faces_data=faces_data.reshape(len(faces_data),-1)

os.makedirs('data', exist_ok=True)

names_to_add = [name] * len(faces_data)
if 'names.pkl' not in os.listdir('data/'):
    with open("data/names.pkl","wb") as f:
        pickle.dump(names_to_add,f)
else:
    with open("data/names.pkl","rb") as f:
        names=pickle.load(f)
    names = names + names_to_add
    with open("data/names.pkl","wb") as f:
        pickle.dump(names,f)

if 'faces_data.pkl' not in os.listdir('data/'):
    with open("data/faces_data.pkl","wb") as f:
        pickle.dump(faces_data,f)
else:
    with open("data/faces_data.pkl","rb") as f:
        faces=pickle.load(f)
    faces=np.append(faces,faces_data,axis=0)
    with open("data/faces_data.pkl","wb") as f:
        pickle.dump(faces,f)