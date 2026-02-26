import os
import cv2
import numpy as np
from pathlib import Path
import config
from datetime import datetime
import db

DATA_DIR = Path(config.DATA_DIR)
CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"

def ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

def capture_images(roll, name, samples=20):
    ensure_dirs()
    cam = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
    count = 0
    person_dir = DATA_DIR / str(roll)
    person_dir.mkdir(parents=True, exist_ok=True)
    print("Starting image capture. Look at the camera...")
    while True:
        ret, frame = cam.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        for (x,y,w,h) in faces:
            count += 1
            face_img = gray[y:y+h, x:x+w]
            file_path = person_dir / f"{roll}_{count}.jpg"
            cv2.imwrite(str(file_path), face_img)
            cv2.rectangle(frame, (x,y),(x+w,y+h),(255,0,0),2)
        cv2.imshow('Capturing images - Press q to quit', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if count >= samples:
            break
    cam.release()
    cv2.destroyAllWindows()
    return count

def train_recognizer():
    ensure_dirs()
    # prepare training data
    faces = []
    labels = []
    for person_folder in DATA_DIR.iterdir():
        if not person_folder.is_dir():
            continue
        roll = person_folder.name
        for img_path in person_folder.glob("*.jpg"):
            img = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue
            faces.append(img)
            try:
                lbl = int(roll)
            except:
                lbl = 0
            labels.append(lbl)
    if len(faces) == 0:
        raise RuntimeError("No training images found. Capture images first.")
    # Create recognizer - requires opencv-contrib
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
    except Exception as e:
        raise RuntimeError("cv2.face not available. Install opencv-contrib-python.") from e
    recognizer.train(faces, np.array(labels))
    model_path = DATA_DIR / "trainer.yml"
    recognizer.write(str(model_path))
    return str(model_path)

def recognize_and_mark(display=True):
    ensure_dirs()
    model_path = DATA_DIR / "trainer.yml"
    if not model_path.exists():
        raise RuntimeError("Model not trained. Run training first.")
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(str(model_path))
    except Exception as e:
        raise RuntimeError("cv2.face not available. Install opencv-contrib-python.") from e
    face_cascade = cv2.CascadeClassifier(CASCADE_PATH)
    cam = cv2.VideoCapture(0)
    print("Starting recognition. Press q to quit.")
    while True:
        ret, frame = cam.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        for (x,y,w,h) in faces:
            face_img = gray[y:y+h, x:x+w]
            label, conf = recognizer.predict(face_img)
            student = None
            conn_students = db.get_students()
            for s in conn_students:
                try:
                    if int(s['roll']) == int(label):
                        student = s
                        break
                except:
                    if s['id'] == label:
                        student = s
                        break
            if student is None and conn_students:
                student = conn_students[0]
            if student:
                date = datetime.now().date()
                time = datetime.now().time().strftime('%H:%M:%S')
                marked = db.mark_attendance(student['id'], date, time)
                status = "Marked" if marked else "Already"
                print(f"{student['name']} ({student['roll']}) - {status} - {time}")
                if display:
                    cv2.putText(frame, f"{student['name']} {status}", (x,y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0),2)
            cv2.rectangle(frame, (x,y),(x+w,y+h),(255,0,0),2)
        if display:
            cv2.imshow('Recognition - Press q to quit', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    cam.release()
    cv2.destroyAllWindows()
