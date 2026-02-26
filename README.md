# Face Recognition Attendance System (Python, Flask, OpenCV, MySQL)

## Overview
This project is a simple face-recognition-based attendance system using:
- Python 3.8+
- Flask (web interface)
- OpenCV (face detection & LBPH recognizer)
- MySQL (attendance storage) via `mysql-connector-python`

### Features
- Register students (capture face images via webcam)
- Train recognizer on captured images (LBPH)
- Recognize faces in real-time and mark attendance in MySQL
- Simple web UI to trigger actions and view attendance

## Setup (quick)
1. Create & activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate      # Linux/macOS
   venv\Scripts\activate       # Windows
   ```

2. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

3. Start MySQL server and create database & table:
   Use the provided `db_init.sql` or run these SQL commands:
   ```sql
   CREATE DATABASE face_attendance;
   USE face_attendance;

   CREATE TABLE students (
       id INT AUTO_INCREMENT PRIMARY KEY,
       name VARCHAR(255),
       roll VARCHAR(100) UNIQUE
   );

   CREATE TABLE attendance (
       id INT AUTO_INCREMENT PRIMARY KEY,
       student_id INT,
       date DATE,
       time TIME,
       UNIQUE (student_id, date),
       FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
   );
   ```

4. Edit `config.py` and set your MySQL credentials.

5. Run the Flask app:
   ```bash
   python app.py
   ```
   By default it will run on http://127.0.0.1:5000

## Notes
- Make sure you install `opencv-contrib-python` (required for `cv2.face` module).
- If you encounter `AttributeError: module 'cv2' has no attribute 'face'`, install:
  ```
  pip install opencv-contrib-python
  ```

## Project Structure
```
face_recognition_attendance/
├─ app.py
├─ face_recog.py
├─ db.py
├─ config.py
├─ requirements.txt
├─ db_init.sql
├─ templates/
│  ├─ index.html
│  ├─ register.html
│  ├─ train.html
│  └─ attendance.html
└─ static/
   └─ style.css
```

Happy testing!