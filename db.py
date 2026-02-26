import mysql.connector
import config

def get_connection():
    conn = mysql.connector.connect(
        host=config.DB_HOST,
        user=config.DB_USER,
        password=config.DB_PASSWORD,
        database=config.DB_NAME
    )
    return conn

def add_student(name, roll):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO students (name, roll) VALUES (%s,%s)", (name, roll))
    conn.commit()
    sid = cur.lastrowid
    cur.close()
    conn.close()
    return sid

def get_students():
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM students")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def mark_attendance(student_id, date, time):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO attendance (student_id, date, time) VALUES (%s,%s,%s)", (student_id, date, time))
        conn.commit()
        ok = True
    except mysql.connector.IntegrityError:
        # attendance for today already exists
        ok = False
    cur.close()
    conn.close()
    return ok

def get_attendance_for_date(date):
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("""SELECT a.id, s.name, s.roll, a.date, a.time
                   FROM attendance a JOIN students s ON a.student_id = s.id
                   WHERE a.date = %s""", (date,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows
