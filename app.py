#Tushar Borole
#Python 2.7

from flask import Flask,send_from_directory,render_template
from flask_restful import Resource, Api
from package.patient import Patients, Patient
from package.doctor import Doctors, Doctor
from package.appointment import Appointments, Appointment
from package.common import Common
from package.auth import PatientLogin, PatientRegister, AdminLogin, AdminRegister, Logout
import json
import sqlite3


def initialize_database():
    """Initialize and verify database schema on application startup"""
    
    with open('config.json') as f:
        config = json.load(f)
    
    db_file = config['database']
    conn = sqlite3.connect(db_file)
    conn.execute('pragma foreign_keys=ON')
    cursor = conn.cursor()
    
    try:
        # Check if patient table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='patient'")
        table_exists = cursor.fetchone() is not None
        
        if table_exists:
            # Check schema
            cursor.execute("PRAGMA table_info(patient)")
            columns = {col[1]: col for col in cursor.fetchall()}
            
            needs_migration = 'pat_email' not in columns or 'pat_password' not in columns
            
            if needs_migration:
                print("[DB] Detected schema mismatch. Migrating database...")
                
                # Drop and recreate the table with correct schema
                cursor.execute("DROP TABLE IF EXISTS patient")
                cursor.execute('''CREATE TABLE patient
                (pat_id INTEGER PRIMARY KEY AUTOINCREMENT,
                pat_first_name TEXT NOT NULL,
                pat_last_name TEXT NOT NULL,
                pat_email TEXT NOT NULL UNIQUE,
                pat_password TEXT NOT NULL,
                pat_insurance_no TEXT,
                pat_ph_no TEXT NOT NULL,
                pat_date DATE DEFAULT (datetime('now','localtime')),
                pat_address TEXT NOT NULL)''')
                
                conn.commit()
                print("[DB] Patient table schema corrected")
        
        # Create tables if they don't exist
        cursor.execute('''CREATE TABLE IF NOT EXISTS patient
        (pat_id INTEGER PRIMARY KEY AUTOINCREMENT,
        pat_first_name TEXT NOT NULL,
        pat_last_name TEXT NOT NULL,
        pat_email TEXT NOT NULL UNIQUE,
        pat_password TEXT NOT NULL,
        pat_insurance_no TEXT,
        pat_ph_no TEXT NOT NULL,
        pat_date DATE DEFAULT (datetime('now','localtime')),
        pat_address TEXT NOT NULL)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS doctor
        (doc_id INTEGER PRIMARY KEY AUTOINCREMENT,
        doc_first_name TEXT NOT NULL,
        doc_last_name TEXT NOT NULL,
        doc_ph_no TEXT NOT NULL,
        doc_date DATE DEFAULT (datetime('now','localtime')),
        doc_address TEXT NOT NULL)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS appointment
        (app_id INTEGER PRIMARY KEY AUTOINCREMENT,
        pat_id INTEGER NOT NULL,
        doc_id INTEGER NOT NULL,
        appointment_date DATE NOT NULL,
        FOREIGN KEY(pat_id) REFERENCES patient(pat_id),
        FOREIGN KEY(doc_id) REFERENCES doctor(doc_id))''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS admin
        (admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_name TEXT NOT NULL,
        admin_username TEXT NOT NULL UNIQUE,
        admin_email TEXT NOT NULL UNIQUE,
        admin_password TEXT NOT NULL,
        admin_date DATE DEFAULT (datetime('now','localtime')))''')
        
        conn.commit()
        print("[DB] Database initialized successfully")
        
    except Exception as e:
        print(f"[DB] Error during database initialization: {e}")
        raise
    finally:
        conn.close()


with open('config.json') as data_file:
    config = json.load(data_file)

app = Flask(__name__, static_url_path='', static_folder='static')
api = Api(app)

# Initialize database on startup
print("[APP] Starting Hospital Management System...")
initialize_database()

# Authentication Routes
api.add_resource(PatientLogin, '/patient-login')
api.add_resource(PatientRegister, '/patient-register')
api.add_resource(AdminLogin, '/admin-login')
api.add_resource(AdminRegister, '/admin-register')
api.add_resource(Logout, '/logout')

# Existing Routes
api.add_resource(Patients, '/patient')
api.add_resource(Patient, '/patient/<int:id>')
api.add_resource(Doctors, '/doctor')
api.add_resource(Doctor, '/doctor/<int:id>')
api.add_resource(Appointments, '/appointment')
api.add_resource(Appointment, '/appointment/<int:id>')
api.add_resource(Common, '/common')

# Routes

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/index.html')
def index_html():
    return app.send_static_file('index.html')

@app.route('/patient.html')
def patient_dashboard():
    return app.send_static_file('patient.html')

@app.route('/doctor.html')
def doctor_dashboard():
    return app.send_static_file('doctor.html')

@app.route('/appointment.html')
def appointment_page():
    return app.send_static_file('appointment.html')

@app.route('/patient-login.html')
def patient_login():
    return app.send_static_file('patient-login.html')

@app.route('/patient-register.html')
def patient_register():
    return app.send_static_file('patient-register.html')

@app.route('/admin-login.html')
def admin_login():
    return app.send_static_file('admin-login.html')

@app.route('/admin-register.html')
def admin_register_page():
    return app.send_static_file('admin-register.html')

@app.route('/admin-register')
def admin_register_get():
    # If someone visits /admin-register in browser, serve the HTML page (POST endpoint handled by API)
    return app.send_static_file('admin-register.html')


if __name__ == '__main__':
    print(f"[APP] Running on http://{config['host']}:{config['port']}")
    app.run(debug=True,host=config['host'],port=config['port'])