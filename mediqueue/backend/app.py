from flask import Flask, request, jsonify
from flask_socketio import SocketIO, emit
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Mail, Message
from flask import send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}}, supports_credentials=True)

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'mediqueue2026@gmail.com'
app.config['MAIL_PASSWORD'] = 'xkrhunjfqwcomsiq'  # Gmail App Password
app.config['MAIL_DEFAULT_SENDER'] = 'mediqueue2026@gmail.com'

mail = Mail(app)


DB_NAME = "mediqueue.db"
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")

# ---------------- DATABASE CONNECTION ----------------
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- INITIALIZE DATABASE ----------------
def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        phone TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS admin(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS departments(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS doctors(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        department_id INTEGER,
        qualification TEXT,
        days TEXT,
        time TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS appointments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    doctor_id INTEGER,
    patient_name TEXT,
    email TEXT,   -- ✅ ADD THIS
    date TEXT,
    time TEXT,
    token_no INTEGER,
    status TEXT DEFAULT 'Waiting'
)
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS consultation_status (
    doctor_id INTEGER,
    date TEXT,
    slot TEXT,
    started INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()

init_db()

def send_email(to, subject, body):
    try:
        msg = Message(subject, recipients=[to])
        msg.body = body
        mail.send(msg)
    except Exception as e:
        print("Email error:", e)

import threading   # (if not already added at top)

def send_async_email(to, subject, body):
    def send():
        with app.app_context():   # ✅ REQUIRED
            send_email(to, subject, body)

    thread = threading.Thread(target=send)
    thread.start()
# ---------------- EMAIL TEMPLATES ----------------

def send_appointment_confirmation(email, patient, doctor, dept, date, time, token):
    subject = "Appointment Confirmed ✅"
    body = f"""Hello {patient},

Your appointment has been successfully booked.

Doctor: {doctor}
Department: {dept}
Date: {date}
Time: {time}
Token Number: {token}

Please arrive 10 minutes early.

Thank you,
MediQueue"""
    send_async_email(email, subject, body)


def send_queue_update(email, patient, token, people_ahead):
    subject = "Queue Update ⏳"
    wait_time = people_ahead * 10
    body = f"""Hello {patient},

Here is your current queue status:

Token Number: {token}
People Ahead: {people_ahead}
Approx Waiting Time: {wait_time} minutes

Please stay nearby.

-MediQueue"""
    send_async_email(email, subject, body)


def send_token_call(email, patient, doctor, token):
    subject = "Your Turn Now 🚨"
    body = f"""Hello {patient},

Your token is now being called.

Doctor:  {doctor}
Token Number: {token}

Please proceed immediately to the consultation room.

-MediQueue"""
    send_async_email(email, subject, body)


def send_next_warning(email, patient):
    subject = "Be Ready ⏳"
    body = f"""Hello {patient},

You are next in line!

Only 1 patient ahead of you.

Please get ready.

-MediQueue"""
    send_async_email(email, subject, body)

def send_missed(email, patient):
    subject = "Appointment Missed ⚠️"
    body = f"""Hello {patient},

You missed your token.

You can rejoin the queue if needed.

-MediQueue"""
    send_async_email(email, subject, body)


def send_revisit(email, patient):
    subject = "Revisit Scheduled 🔁"
    body = f"""Hello {patient},

You have been moved to revisit queue.

Please wait for your next turn.

-MediQueue"""
    send_async_email(email, subject, body)


def send_completed(email, patient):
    subject = "Consultation Completed ✅"
    body = f"""Hello {patient},

Your consultation is completed.

We wish you good health!

-MediQueue"""
    send_async_email(email, subject, body)

def send_cancelled(email, patient):
    subject = "Appointment Cancelled ❌"
    body = f"""Hello {patient},

Your appointment has been cancelled due to schedule reset.

Please rebook.

-MediQueue"""
    send_async_email(email, subject, body)
# ---------------- CREATE DEFAULT ADMIN ----------------
def create_default_admin():
    conn = get_db()
    c = conn.cursor()

    password = generate_password_hash("admin123")

    try:
        c.execute("INSERT INTO admin(username,password) VALUES(?,?)",
                  ("admin", password))
        conn.commit()
    except:
        pass

    conn.close()

create_default_admin()


# ---------------- USER SIGNUP ----------------
@app.route("/signup", methods=["POST"])
def signup():

    data = request.json

    conn = get_db()
    c = conn.cursor()

    try:
        c.execute("INSERT INTO users(name,email,password,phone) VALUES(?,?,?,?)",
                  (data["name"], data["email"],
                   generate_password_hash(data["password"]),
                   data["phone"]))

        conn.commit()
        return jsonify({"status": "success"})

    except:
        return jsonify({"status": "error", "message": "Email already exists"})

    finally:
        conn.close()


# ---------------- USER LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():

    data = request.json

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM users WHERE email=?", (data["email"],))
    user = c.fetchone()

    conn.close()

    if user and check_password_hash(user["password"], data["password"]):

        return jsonify({
            "status": "success",
            "user": {
                "id": user["id"],
                "name": user["name"],
                "email": user["email"]
            }
        })

    return jsonify({"status": "error", "message": "Invalid login"})


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin_login", methods=["POST"])
def admin_login():

    data = request.json

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM admin WHERE username=?", (data["username"],))
    admin = c.fetchone()

    conn.close()

    if admin and check_password_hash(admin["password"], data["password"]):
        return jsonify({"status": "success"})

    return jsonify({"status": "error"})


# ---------------- BOOK APPOINTMENT ----------------
@app.route("/book_appointment", methods=["POST"])
def book():
    data = request.json

    # SAFE GET (avoid crash)
    user_id = data.get("user_id")
    doctor_id = data.get("doctor_id")
    patient_name = data.get("patient_name")
    date = data.get("date")
    time = data.get("time")
    email = data.get("email")

    print("📥 Incoming data:", data)  # DEBUG

    if not doctor_id or not date or not time:
        return jsonify({"status": "error", "message": "Missing data"}), 400

    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT COALESCE(MAX(token_no),0)+1
        FROM appointments
        WHERE doctor_id=? AND date=?
    """, (doctor_id, date))

    token = c.fetchone()[0]

    c.execute("""
        INSERT INTO appointments
        (user_id, doctor_id, patient_name, email, date, time, token_no)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, doctor_id, patient_name, email, date, time, token))

    appointment_id = c.lastrowid



    conn.commit()
    # get doctor + department
    c.execute("""
    SELECT d.name as doctor, dp.name as dept
    FROM doctors d
    JOIN departments dp ON d.department_id = dp.id
    WHERE d.id=?
    """, (doctor_id,))
    doc = c.fetchone()

    if email and doc:
        send_appointment_confirmation(
        email,
        patient_name,
        doc["doctor"],
        doc["dept"],
        date,
        time,
        token
    )
    

    

    conn.close()

    return jsonify({
        "status": "success",
        "token": token,
        "appointment_id": appointment_id
    })
 

# ---------------- GET DEPARTMENTS + DOCTORS ----------------
@app.route("/get_departments")
def get_departments():

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    SELECT doctors.id,doctors.name,doctors.qualification,
    doctors.days,doctors.time,departments.name as department
    FROM doctors
    JOIN departments ON doctors.department_id=departments.id
    """)

    rows = c.fetchall()

    result = {}

    for r in rows:

        dept = r["department"]

        if dept not in result:
            result[dept] = []

        result[dept].append({
            "id": r["id"],
            "name": r["name"],
            "qualification": r["qualification"],
            "days": r["days"],
            "time": r["time"]
        })

    conn.close()

    return jsonify(result)


# ---------------- GET ALL DEPARTMENTS ----------------
@app.route("/all_departments")
def all_departments():

    conn = get_db()
    c = conn.cursor()

    c.execute("SELECT * FROM departments")

    rows = c.fetchall()

    conn.close()

    return jsonify([dict(r) for r in rows])


# ---------------- ADD DOCTOR ----------------
@app.route("/add_doctor", methods=["POST"])
def add_doctor():

    data = request.json

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    INSERT INTO doctors(name,department_id,qualification,days,time)
    VALUES(?,?,?,?,?)
    """,
              (data["name"], data["department_id"],
               data["qualification"],
               data["days"], data["time"]))

    conn.commit()
    conn.close()

    return jsonify({"status": "success"})


# ---------------- EDIT DOCTOR ----------------
@app.route("/edit_doctor/<int:id>", methods=["POST"])
def edit_doctor(id):

    data = request.json

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    UPDATE doctors
    SET name=?,qualification=?,days=?,time=?
    WHERE id=?
    """,
              (data["name"], data["qualification"],
               data["days"], data["time"], id))

    conn.commit()
    conn.close()

    return jsonify({"status": "updated"})


# ---------------- DELETE DOCTOR ----------------
@app.route("/delete_doctor/<int:id>", methods=["DELETE"])
def delete_doctor(id):

    conn = get_db()
    c = conn.cursor()

    c.execute("DELETE FROM doctors WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return jsonify({"status": "deleted"})


# ---------------- DOCTOR DASHBOARD ----------------
@app.route("/doctor_patients/<int:doctor_id>/<date>/<slot>")
def doctor_patients(doctor_id, date, slot):

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    SELECT id,token_no,patient_name,status
    FROM appointments
    WHERE doctor_id=? AND date=? AND time=?
    ORDER BY token_no
    """, (doctor_id, date, slot))

    rows = c.fetchall()

    conn.close()

    return jsonify([dict(r) for r in rows])


# ---------------- START CONSULTATION ----------------
@app.route("/start_consultation/<int:doctor_id>/<date>/<slot>", methods=["POST"])
def start_consultation(doctor_id, date, slot):

    conn = get_db()
    c = conn.cursor()

    # ✅ Check if already started
    c.execute("""
    SELECT started FROM consultation_status
    WHERE doctor_id=? AND date=? AND slot=?
    """, (doctor_id, date, slot))

    row = c.fetchone()

    if row and row["started"] == 1:
        conn.close()
        return jsonify({"message": "Already Started"})

    # ✅ Start consultation
    c.execute("""
    INSERT INTO consultation_status (doctor_id,date,slot,started)
    VALUES (?,?,?,1)
    """, (doctor_id, date, slot))

    conn.commit()
    conn.close()

    return jsonify({"message": "Consultation Started"})
# ---------------- NEXT TOKEN ----------------
@app.route("/next_token/<int:doctor_id>", methods=["POST"])
def next_token(doctor_id):

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    UPDATE appointments
    SET status='Completed'
    WHERE doctor_id=? AND status='Calling'
    """, (doctor_id,))

    c.execute("""
    UPDATE appointments
    SET status='Calling'
    WHERE id = (
        SELECT id FROM appointments
        WHERE doctor_id=? AND status='Waiting'
        ORDER BY token_no LIMIT 1
    )
    """, (doctor_id,))

    conn.commit()
    conn.close()

    return jsonify({"status": "next token"})


# ---------------- QUEUE STATUS ----------------
@app.route("/queue_status/<int:doctor_id>/<date>")
def queue_status(doctor_id, date):
    # Get slot from the URL parameters (e.g., ?slot=10:00 AM)
    slot = request.args.get('slot')
    
    conn = get_db()
    c = conn.cursor()

   # Base Query
    query_current = "SELECT token_no FROM appointments WHERE doctor_id=? AND date=? AND status='Calling'"
    query_waiting = "SELECT token_no FROM appointments WHERE doctor_id=? AND date=? AND status='Waiting'"

    params_current = [doctor_id, date]
    params_waiting = [doctor_id, date]

    if slot:
        query_current += " AND time=?"
        query_waiting += " AND time=?"
        params_current.append(slot)
        params_waiting.append(slot)

# Current token
    c.execute(query_current, params_current)
    row = c.fetchone()
    current = row["token_no"] if row else 0

# Waiting tokens
    c.execute(query_waiting + " ORDER BY token_no ASC", params_waiting)
    waiting = [r["token_no"] for r in c.fetchall()]

    conn.close()
    return jsonify({
        "current": current,
        "waiting": waiting
    })
@app.route("/booking_details/<int:id>")
def booking_details(id):

    conn=get_db()
    c=conn.cursor()

    c.execute("""
    SELECT a.token_no,a.date,a.time,a.patient_name,
    d.id as doctor_id,d.name as doctor
    FROM appointments a
    JOIN doctors d ON a.doctor_id=d.id
    WHERE a.id=?
    """,(id,))

    row=c.fetchone()

    conn.close()

    if not row:
        return jsonify({"status":"error"})

    return jsonify({
        "token":row["token_no"],
        "doctor_id":row["doctor_id"],
        "doctor":row["doctor"],
        "day":row["date"],
        "slot":row["time"]
    })

@app.route("/doctor_schedule/<int:doctor_id>")
def doctor_schedule(doctor_id):

    conn=get_db()
    c=conn.cursor()

    c.execute("""
    SELECT name,days,time
    FROM doctors
    WHERE id=?
    """,(doctor_id,))

    doctor=c.fetchone()

    conn.close()

    if not doctor:
        return jsonify({"status":"error"})

    days_list=[d.strip() for d in doctor["days"].split(",")]
    slots_list=[s.strip() for s in doctor["time"].split(",")]

    return jsonify({
        "name":doctor["name"],
        "days":days_list,
        "slots":slots_list
    })

@app.route("/reset_appointments/<int:doctor_id>/<date>/<slot>", methods=["DELETE"])
def reset_appointments(doctor_id, date, slot):

    conn = get_db()
    c = conn.cursor()

# ✅ ADD THIS BEFORE DELETE
    c.execute("""
    SELECT patient_name, email FROM appointments
        WHERE doctor_id=? AND date=? AND time=?
""",(doctor_id,date,slot))

    patients = c.fetchall()

    for p in patients:
        if p["email"]:
            send_cancelled(p["email"], p["patient_name"])

    # delete all tokens
    c.execute("""
    DELETE FROM appointments
    WHERE doctor_id=? AND date=? AND time=?
    """,(doctor_id,date,slot))

    # reset consultation start
    c.execute("""
    DELETE FROM consultation_status
    WHERE doctor_id=? AND date=? AND slot=?
    """,(doctor_id,date,slot))

    conn.commit()
    conn.close()

    return jsonify({"status":"reset complete"})
@app.route("/check_consultation/<int:doctor_id>/<date>/<slot>")
def check_consultation(doctor_id,date,slot):

    conn=get_db()
    c=conn.cursor()

    c.execute("""
    SELECT started FROM consultation_status
    WHERE doctor_id=? AND date=? AND slot=?
    """,(doctor_id,date,slot))

    row=c.fetchone()

    conn.close()

    if row and row["started"]==1:
        return jsonify({"status":"started"})
    else:
        return jsonify({"status":"not_started"})

@app.route("/call_next/<int:doctor_id>/<date>/<slot>", methods=["POST"])
def call_next(doctor_id, date, slot):

    conn = get_db()
    c = conn.cursor()

    # ✅ Only allow if consultation started
    c.execute("""
    SELECT started FROM consultation_status
    WHERE doctor_id=? AND date=? AND slot=?
    """, (doctor_id, date, slot))

    row = c.fetchone()

    if not row or row["started"] != 1:
        conn.close()
        return jsonify({"status": "not started"})

    # ✅ Complete previous calling
    c.execute("""
    UPDATE appointments
    SET status='Completed'
    WHERE doctor_id=? AND date=? AND time=? AND status='Calling'
    """,(doctor_id,date,slot))

    # ✅ Get next waiting
    c.execute("""
    SELECT id FROM appointments
    WHERE doctor_id=? AND date=? AND time=? AND status='Waiting'
    ORDER BY token_no LIMIT 1
    """,(doctor_id,date,slot))

    row = c.fetchone()

    if not row:
        conn.close()
        return jsonify({"status":"no patient"})

    # ✅ Set new calling
    c.execute("""
    UPDATE appointments
    SET status='Calling'
    WHERE id=?
    """,(row["id"],))

    

    c.execute("""
    SELECT a.patient_name, a.email, a.token_no, d.name as doctor
    FROM appointments a
    JOIN doctors d ON a.doctor_id = d.id
    WHERE a.id=?
    """, (row["id"],))

    patient = c.fetchone()

    if patient and patient["email"]:
        send_token_call(
        patient["email"],
        patient["patient_name"],
        patient["doctor"],
        patient["token_no"]   # ✅ correct token
    )
    c.execute("""
    SELECT patient_name, email, token_no
    FROM appointments
    WHERE doctor_id=? AND date=? AND time=? AND status='Waiting'
    ORDER BY token_no
    """, (doctor_id, date, slot))

    waiting_list = c.fetchall()

    for idx, p in enumerate(waiting_list):
        people_ahead = idx

        if p["email"]:
            send_queue_update(
            p["email"],
            p["patient_name"],
            p["token_no"],
            people_ahead
        )

        # 🔔 Alert for next patient
        if people_ahead == 1:
            send_next_warning(p["email"], p["patient_name"])
    conn.commit()
    socketio.emit("queue_updated", {
    "doctor_id": doctor_id,
    "date": date,
    "slot": slot
})
    conn.close()

    return jsonify({"status":"called"})
@app.route("/complete_token/<int:id>", methods=["POST"])
def complete_token(id):

    conn=get_db()
    c=conn.cursor()

    c.execute("""
    UPDATE appointments
    SET status='Completed'
    WHERE id=?
    """,(id,))

    # 🔹 Get patient details
    c.execute("""
    SELECT patient_name, email FROM appointments WHERE id=?
    """, (id,))
    row = c.fetchone()

    

# ✅ ADD HERE
    if row and row["email"]:
        send_completed(row["email"], row["patient_name"])

    conn.commit()
    conn.close()

    return jsonify({"status":"completed"})

@app.route("/absent_token/<int:id>", methods=["POST"])
def absent_token(id):

    conn=get_db()
    c=conn.cursor()

    c.execute("""
    UPDATE appointments
    SET status='Absent'
    WHERE id=?
    """,(id,))

    # 🔹 Get patient details
    c.execute("""
    SELECT patient_name, email FROM appointments WHERE id=?
    """, (id,))
    row = c.fetchone()


    if row and row["email"]:
        send_missed(row["email"], row["patient_name"])
    conn.commit()
    conn.close()

    return jsonify({"status":"absent"})
@app.route("/return_token/<int:id>", methods=["POST"])
def return_token(id):

    conn = get_db()
    c = conn.cursor()

    # get doctor, date, slot of that appointment
    c.execute("""
        SELECT doctor_id, date, time
        FROM appointments
        WHERE id=?
    """,(id,))

    appt = c.fetchone()

    doctor_id = appt["doctor_id"]
    date = appt["date"]
    slot = appt["time"]

    # shift all waiting tokens forward
    c.execute("""
        UPDATE appointments
        SET token_no = token_no + 1
        WHERE doctor_id=? AND date=? AND time=? AND status='Waiting'
    """,(doctor_id,date,slot))

    # move returned patient to first position
    c.execute("""
        UPDATE appointments
        SET status='Waiting', token_no=1
        WHERE id=?
    """,(id,))

    conn.commit()
    conn.close()

    return jsonify({"status":"returned"})

@app.route("/doctor_queue/<int:doctor_id>/<date>/<slot>")
def doctor_queue(doctor_id, date, slot):
    conn = get_db()
    c = conn.cursor()

    # Filter EVERYTHING by doctor_id, date, AND slot (time)
    common_where = "WHERE doctor_id=? AND date=? AND time=?"
    params = (doctor_id, date, slot)

   # ---------------- WAITING ----------------
    # ---------------- WAITING ----------------
    c.execute(f"""
    SELECT id, token_no, patient_name, status FROM appointments {common_where} AND status='Waiting'ORDER BY token_no ASC""", params)
    waiting = [dict(r) for r in c.fetchall()]

    # ---------------- CALLING ----------------
    c.execute(f"SELECT id, token_no, patient_name, status FROM appointments {common_where} AND status='Calling'", params)
    calling = [dict(r) for r in c.fetchall()]

    # ---------------- ABSENT ----------------
   # ABSENT + REVISIT
    c.execute(f"""
    SELECT id, token_no, patient_name, status 
    FROM appointments {common_where} 
    AND (status='Absent' OR status='Revisit')
    """, params)

    absent = [dict(r) for r in c.fetchall()]
    conn.close()
    return jsonify({
        "waiting": waiting,
        "calling": calling,
        "absent": absent
    })
@app.route("/token_status/<int:id>")
def token_status(id):

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    SELECT status FROM appointments WHERE id=?
    """, (id,))

    row = c.fetchone()
    conn.close()

    if not row:
        return jsonify({"status": "error"})

    return jsonify({"status": row["status"]})

@app.route("/revisit_token/<int:id>", methods=["POST"])
def revisit_token(id):

    conn = get_db()
    c = conn.cursor()

    # Move patient to Absent/Revisit queue
    c.execute("""
        UPDATE appointments
        SET status='Revisit'
        WHERE id=?
    """, (id,))

    # 🔹 Get patient details
    c.execute("""
    SELECT patient_name, email FROM appointments WHERE id=?
    """, (id,))
    row = c.fetchone()



    conn.commit()
    if row and row["email"]:
        send_revisit(row["email"], row["patient_name"])
    conn.close()

    return jsonify({"status": "moved to revisit"})  
@app.route("/move_to_waiting/<int:id>", methods=["POST"])
def move_to_waiting(id):

    conn = get_db()
    c = conn.cursor()

    # Just change status back to Waiting (KEEP SAME TOKEN)
    c.execute("""
        UPDATE appointments
        SET status='Waiting'
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return jsonify({"status": "moved to top"}) 
# ---------------- USER APPOINTMENT HISTORY ----------------
@app.route("/user_appointments/<int:user_id>")
def user_appointments(user_id):

    conn = get_db()
    c = conn.cursor()

    c.execute("""
    SELECT 
        a.token_no,
        a.date,
        a.time,
        a.patient_name,
        a.status,
        d.name as doctor,
        dp.name as department
    FROM appointments a
    JOIN doctors d ON a.doctor_id = d.id
    JOIN departments dp ON d.department_id = dp.id
    WHERE a.user_id=?
    ORDER BY a.date DESC, a.token_no DESC
    """, (user_id,))

    rows = c.fetchall()
    conn.close()

    return jsonify([dict(r) for r in rows])
@app.route("/clear_history/<int:user_id>", methods=["DELETE"])
def clear_history(user_id):

    conn = get_db()
    c = conn.cursor()

    # delete only that user's appointments
    c.execute("DELETE FROM appointments WHERE user_id=?", (user_id,))

    conn.commit()
    conn.close()

    return jsonify({"status": "history cleared"})

from flask import send_from_directory

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/departments")
def departments():
    return send_from_directory("static", "departments.html")

@app.route("/dashboard")
def dashboard():
    return send_from_directory("static", "dashboard.html")

@app.route("/login")
def login_page():
    return send_from_directory("static", "login.html")

@app.route("/booking")
def booking_page():
    return send_from_directory("static", "booking.html")

@app.route("/status")
def status_page():
    return send_from_directory("static", "status.html")
@app.route("/records")
def records_page():
    return send_from_directory("static", "records.html")

# ---------------- RUN SERVER ----------------
# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=5055, debug=True)