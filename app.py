from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'one-health-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///one_health.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'index'

# Database Models
class Doctor(UserMixin, db.Model):
    __tablename__ = 'doctors'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    medical_license_id = db.Column(db.String(50), unique=True, nullable=False)
    medical_records = db.relationship('MedicalRecord', backref='doctor', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Patient(UserMixin, db.Model):
    __tablename__ = 'patients'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    blood_group = db.Column(db.String(10))
    allergies = db.Column(db.Text)
    medical_records = db.relationship('MedicalRecord', backref='patient', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class MedicalRecord(db.Model):
    __tablename__ = 'medical_records'
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctors.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    diagnosis = db.Column(db.Text, nullable=False)
    prescription = db.Column(db.Text)
    clinical_notes = db.Column(db.Text)

@login_manager.user_loader
def load_user(user_id):
    # Check if user is doctor or patient
    doctor = Doctor.query.get(int(user_id))
    if doctor:
        return doctor
    patient = Patient.query.get(int(user_id))
    return patient

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/doctor/register', methods=['GET', 'POST'])
def doctor_register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        medical_license_id = request.form.get('medical_license_id')
        
        # Check if email or license ID already exists
        if Doctor.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('doctor_register'))
        
        if Doctor.query.filter_by(medical_license_id=medical_license_id).first():
            flash('Medical License ID already registered', 'error')
            return redirect(url_for('doctor_register'))
        
        # Create new doctor
        doctor = Doctor(name=name, email=email, medical_license_id=medical_license_id)
        doctor.set_password(password)
        
        db.session.add(doctor)
        db.session.commit()
        
        flash('Doctor registration successful! Please login.', 'success')
        return redirect(url_for('doctor_login'))
    
    return render_template('auth.html', user_type='doctor', action='register')

@app.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        doctor = Doctor.query.filter_by(email=email).first()
        
        if doctor and doctor.check_password(password):
            login_user(doctor)
            session['user_type'] = 'doctor'
            return redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('auth.html', user_type='doctor', action='login')

@app.route('/patient/register', methods=['GET', 'POST'])
def patient_register():
    if request.method == 'POST':
        name = request.form.get('name')
        phone_number = request.form.get('phone_number')
        password = request.form.get('password')
        blood_group = request.form.get('blood_group')
        allergies = request.form.get('allergies')
        
        # Check if phone number already exists
        if Patient.query.filter_by(phone_number=phone_number).first():
            flash('Phone number already registered', 'error')
            return redirect(url_for('patient_register'))
        
        # Create new patient
        patient = Patient(
            name=name, 
            phone_number=phone_number, 
            blood_group=blood_group,
            allergies=allergies
        )
        patient.set_password(password)
        
        db.session.add(patient)
        db.session.commit()
        
        flash('Patient registration successful! Please login.', 'success')
        return redirect(url_for('patient_login'))
    
    return render_template('auth.html', user_type='patient', action='register')

@app.route('/patient/login', methods=['GET', 'POST'])
def patient_login():
    if request.method == 'POST':
        phone_number = request.form.get('phone_number')
        password = request.form.get('password')
        
        patient = Patient.query.filter_by(phone_number=phone_number).first()
        
        if patient and patient.check_password(password):
            login_user(patient)
            session['user_type'] = 'patient'
            return redirect(url_for('patient_dashboard'))
        else:
            flash('Invalid phone number or password', 'error')
    
    return render_template('auth.html', user_type='patient', action='login')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    return redirect(url_for('index'))

@app.route('/doctor/dashboard')
@login_required
def doctor_dashboard():
    if session.get('user_type') != 'doctor':
        return redirect(url_for('index'))
    
    return render_template('doctor_dashboard.html')

@app.route('/doctor/search_patient', methods=['POST'])
@login_required
def search_patient():
    if session.get('user_type') != 'doctor':
        return redirect(url_for('index'))
    
    phone_number = request.form.get('phone_number')
    patient = Patient.query.filter_by(phone_number=phone_number).first()
    
    if patient:
        medical_records = MedicalRecord.query.filter_by(patient_id=patient.id).order_by(MedicalRecord.date.desc()).all()
        return render_template('doctor_dashboard.html', patient=patient, medical_records=medical_records)
    else:
        flash('Patient not found with this phone number', 'error')
        return render_template('doctor_dashboard.html')

@app.route('/doctor/add_record/<int:patient_id>', methods=['GET', 'POST'])
@login_required
def add_record(patient_id):
    if session.get('user_type') != 'doctor':
        return redirect(url_for('index'))
    
    patient = Patient.query.get_or_404(patient_id)
    
    if request.method == 'POST':
        diagnosis = request.form.get('diagnosis')
        prescription = request.form.get('prescription')
        clinical_notes = request.form.get('clinical_notes')
        
        medical_record = MedicalRecord(
            patient_id=patient_id,
            doctor_id=current_user.id,
            diagnosis=diagnosis,
            prescription=prescription,
            clinical_notes=clinical_notes
        )
        
        db.session.add(medical_record)
        db.session.commit()
        
        flash('Medical record added successfully!', 'success')
        return redirect(url_for('add_record', patient_id=patient_id))
    
    medical_records = MedicalRecord.query.filter_by(patient_id=patient_id).order_by(MedicalRecord.date.desc()).all()
    return render_template('doctor_dashboard.html', patient=patient, medical_records=medical_records, show_add_form=True)

@app.route('/patient/dashboard')
@login_required
def patient_dashboard():
    if session.get('user_type') != 'patient':
        return redirect(url_for('index'))
    
    medical_records = MedicalRecord.query.filter_by(patient_id=current_user.id).order_by(MedicalRecord.date.desc()).all()
    return render_template('patient_dashboard.html', medical_records=medical_records)

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
