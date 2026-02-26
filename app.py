from flask import Flask, render_template, request, redirect, url_for, flash
import os
import db
import config
from datetime import datetime
import face_recog

app = Flask(__name__)
app.secret_key = 'replace-with-a-random-secret'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        name = request.form['name'].strip()
        roll = request.form['roll'].strip()
        if not name or not roll:
            flash('Name and Roll required', 'error')
            return redirect(url_for('register'))
        # Add to DB
        try:
            student_id = db.add_student(name, roll)
        except Exception as e:
            flash(f'Error adding student: {e}', 'error')
            return redirect(url_for('register'))
        # capture images
        try:
            count = face_recog.capture_images(roll, name, samples=20)
            flash(f'Captured {count} images for {name}.', 'success')
        except Exception as e:
            flash(f'Image capture error: {e}', 'error')
        return redirect(url_for('index'))
    return render_template('register.html')

@app.route('/train')
def train():
    try:
        model = face_recog.train_recognizer()
        flash(f'Model trained and saved to {model}', 'success')
    except Exception as e:
        flash(f'Training error: {e}', 'error')
    return redirect(url_for('index'))

@app.route('/recognize')
def recognize():
    try:
        face_recog.recognize_and_mark(display=True)
    except Exception as e:
        flash(f'Recognition error: {e}', 'error')
    return redirect(url_for('index'))

@app.route('/attendance')
def attendance():
    date = request.args.get('date')
    if not date:
        date = datetime.now().date().isoformat()
    rows = db.get_attendance_for_date(date)
    return render_template('attendance.html', rows=rows, date=date)

if __name__ == '__main__':
    # ensure data dir exists
    os.makedirs(config.DATA_DIR, exist_ok=True)
    app.run(debug=True)
