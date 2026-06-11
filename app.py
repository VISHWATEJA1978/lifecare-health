from flask import Flask, render_template, request, redirect, url_for, session, flash
from config import config
from models import db, SuperAdmin, Patient, Doctor, Appointment
from models import SUPER_ADMIN, PATIENT, DOCTOR, PENDING, APPROVED, DELETED, REG_PENDING, REG_APPROVED, REG_DELETED
from datetime import datetime, timedelta
import os

# Create Flask app
app = Flask(__name__)

# Load configuration
env = os.getenv('FLASK_ENV', 'development')
app.config.from_object(config[env])

# Initialize database
db.init_app(app)

# Create all tables
with app.app_context():
    db.create_all()
    # Create default super admin if not exists
    if not SuperAdmin.query.filter_by(username='admin').first():
        admin = SuperAdmin(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()


# ===== HELPER FUNCTIONS =====

def validate_password(password):
    """Validate password: at least 8 chars, contains numbers and alphabets"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    has_num = any(c.isdigit() for c in password)
    has_alpha = any(c.isalpha() for c in password)
    if not (has_num and has_alpha):
        return False, "Password must contain both numbers and alphabets"
    return True, "Valid"


def is_past_date(date_obj):
    """Check if date is in the past"""
    return date_obj < datetime.now().date()


# ===== MAIN ROUTES =====

@app.route('/')
def index():
    """Main page with login/registration options"""
    return render_template('index.html')


# ===== PATIENT ROUTES =====

@app.route('/patient/register', methods=['GET', 'POST'])
def patient_register():
    """Patient registration page"""
    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        dob = request.form.get('dob')
        phone_no = request.form.get('phone_no')
        address = request.form.get('address')
        password = request.form.get('password')
        
        # Validate password
        is_valid, msg = validate_password(password)
        if not is_valid:
            flash(msg, 'danger')
            return redirect(url_for('patient_register'))
        
        # Check if phone number already exists
        existing_patient = Patient.query.filter_by(phone_no=phone_no).first()
        if existing_patient:
            flash('Phone number already registered', 'danger')
            return redirect(url_for('patient_register'))
        
        # Create new patient
        try:
            new_patient = Patient(
                first_name=first_name,
                last_name=last_name,
                date_of_birth=datetime.strptime(dob, '%Y-%m-%d').date(),
                phone_no=phone_no,
                address=address,
                status=REG_PENDING
            )
            new_patient.set_password(password)
            db.session.add(new_patient)
            db.session.commit()
            flash('Registration request submitted! Awaiting admin approval.', 'success')
            return redirect(url_for('patient_login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('patient_register'))
    
    return render_template('patient_register.html')


@app.route('/patient/login', methods=['GET', 'POST'])
def patient_login():
    """Patient login page"""
    if request.method == 'POST':
        phone_no = request.form.get('phone_no')
        password = request.form.get('password')
        
        patient = Patient.query.filter_by(phone_no=phone_no).first()
        
        if patient and patient.check_password(password):
            if patient.status != REG_APPROVED:
                flash('Your registration is not approved yet or has been deleted', 'danger')
                return redirect(url_for('patient_login'))
            
            session['user_id'] = patient.id
            session['user_type'] = PATIENT
            flash(f'Welcome, {patient.first_name}!', 'success')
            return redirect(url_for('patient_dashboard'))
        else:
            flash('Invalid phone number or password', 'danger')
            return redirect(url_for('patient_login'))
    
    return render_template('patient_login.html')


@app.route('/patient/dashboard')
def patient_dashboard():
    """Patient dashboard after login"""
    if 'user_id' not in session or session['user_type'] != PATIENT:
        flash('Please login first', 'warning')
        return redirect(url_for('patient_login'))
    
    patient = Patient.query.get(session['user_id'])
    doctors = Doctor.query.filter_by(status=REG_APPROVED).all()
    appointments = Appointment.query.filter_by(patient_id=patient.id).all()
    
    return render_template('patient_dashboard.html', patient=patient, doctors=doctors, appointments=appointments)


@app.route('/patient/schedule-appointment', methods=['POST'])
def schedule_appointment():
    """Schedule appointment with doctor"""
    if 'user_id' not in session or session['user_type'] != PATIENT:
        flash('Please login first', 'warning')
        return redirect(url_for('patient_login'))
    
    doctor_id = request.form.get('doctor_id')
    appointment_date = request.form.get('appointment_date')
    appointment_time = request.form.get('appointment_time')
    reason = request.form.get('reason')
    
    try:
        apt_date = datetime.strptime(appointment_date, '%Y-%m-%d').date()
        
        # Check if date is in past
        if is_past_date(apt_date):
            flash('Cannot book appointments on past dates', 'danger')
            return redirect(url_for('patient_dashboard'))
        
        # Check if doctor exists
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            flash('Doctor not found', 'danger')
            return redirect(url_for('patient_dashboard'))
        
        # Create appointment
        appointment = Appointment(
            patient_id=session['user_id'],
            doctor_id=doctor_id,
            appointment_date=apt_date,
            appointment_time=appointment_time,
            reason=reason,
            status=PENDING
        )
        db.session.add(appointment)
        db.session.commit()
        flash('Appointment request sent to doctor', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('patient_dashboard'))


@app.route('/patient/update-profile', methods=['GET', 'POST'])
def patient_update_profile():
    """Update patient profile"""
    if 'user_id' not in session or session['user_type'] != PATIENT:
        flash('Please login first', 'warning')
        return redirect(url_for('patient_login'))
    
    patient = Patient.query.get(session['user_id'])
    
    if request.method == 'POST':
        try:
            patient.first_name = request.form.get('first_name')
            patient.last_name = request.form.get('last_name')
            patient.phone_no = request.form.get('phone_no')
            patient.address = request.form.get('address')
            db.session.commit()
            flash('Profile updated successfully', 'success')
            return redirect(url_for('patient_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('patient_update_profile.html', patient=patient)


@app.route('/patient/logout')
def patient_logout():
    """Patient logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))


# ===== DOCTOR ROUTES =====

@app.route('/doctor/register', methods=['GET', 'POST'])
def doctor_register():
    """Doctor registration page"""
    if request.method == 'POST':
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        dob = request.form.get('dob')
        phone_no = request.form.get('phone_no')
        address = request.form.get('address')
        doctor_id = request.form.get('doctor_id')
        speciality = request.form.get('speciality')
        password = request.form.get('password')
        
        # Validate password
        is_valid, msg = validate_password(password)
        if not is_valid:
            flash(msg, 'danger')
            return redirect(url_for('doctor_register'))
        
        # Check if phone or doctor_id already exists
        existing_doctor = Doctor.query.filter_by(phone_no=phone_no).first()
        if existing_doctor:
            flash('Phone number already registered', 'danger')
            return redirect(url_for('doctor_register'))
        
        existing_doctor_id = Doctor.query.filter_by(doctor_id=doctor_id).first()
        if existing_doctor_id:
            flash('Doctor ID already exists', 'danger')
            return redirect(url_for('doctor_register'))
        
        try:
            new_doctor = Doctor(
                first_name=first_name,
                last_name=last_name,
                date_of_birth=datetime.strptime(dob, '%Y-%m-%d').date(),
                phone_no=phone_no,
                address=address,
                doctor_id=doctor_id,
                speciality=speciality,
                status=REG_PENDING
            )
            new_doctor.set_password(password)
            db.session.add(new_doctor)
            db.session.commit()
            flash('Registration request submitted! Awaiting admin approval.', 'success')
            return redirect(url_for('doctor_login'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
            return redirect(url_for('doctor_register'))
    
    return render_template('doctor_register.html')


@app.route('/doctor/login', methods=['GET', 'POST'])
def doctor_login():
    """Doctor login page"""
    if request.method == 'POST':
        doctor_id = request.form.get('doctor_id')
        password = request.form.get('password')
        
        doctor = Doctor.query.filter_by(doctor_id=doctor_id).first()
        
        if doctor and doctor.check_password(password):
            if doctor.status != REG_APPROVED:
                flash('Your registration is not approved yet or has been deleted', 'danger')
                return redirect(url_for('doctor_login'))
            
            session['user_id'] = doctor.id
            session['user_type'] = DOCTOR
            flash(f'Welcome, Dr. {doctor.first_name}!', 'success')
            return redirect(url_for('doctor_dashboard'))
        else:
            flash('Invalid doctor ID or password', 'danger')
            return redirect(url_for('doctor_login'))
    
    return render_template('doctor_login.html')


@app.route('/doctor/dashboard')
def doctor_dashboard():
    """Doctor dashboard after login"""
    if 'user_id' not in session or session['user_type'] != DOCTOR:
        flash('Please login first', 'warning')
        return redirect(url_for('doctor_login'))
    
    doctor = Doctor.query.get(session['user_id'])
    appointments = Appointment.query.filter_by(doctor_id=doctor.id).all()
    
    return render_template('doctor_dashboard.html', doctor=doctor, appointments=appointments)


@app.route('/doctor/appointment/<int:apt_id>/approve', methods=['POST'])
def approve_appointment(apt_id):
    """Approve appointment request"""
    if 'user_id' not in session or session['user_type'] != DOCTOR:
        flash('Please login first', 'warning')
        return redirect(url_for('doctor_login'))
    
    appointment = Appointment.query.get(apt_id)
    
    if not appointment or appointment.doctor_id != session['user_id']:
        flash('Appointment not found', 'danger')
        return redirect(url_for('doctor_dashboard'))
    
    try:
        appointment.status = APPROVED
        db.session.commit()
        flash('Appointment approved', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('doctor_dashboard'))


@app.route('/doctor/appointment/<int:apt_id>/delete', methods=['POST'])
def delete_appointment(apt_id):
    """Delete/Reject appointment request"""
    if 'user_id' not in session or session['user_type'] != DOCTOR:
        flash('Please login first', 'warning')
        return redirect(url_for('doctor_login'))
    
    appointment = Appointment.query.get(apt_id)
    
    if not appointment or appointment.doctor_id != session['user_id']:
        flash('Appointment not found', 'danger')
        return redirect(url_for('doctor_dashboard'))
    
    try:
        appointment.status = DELETED
        db.session.commit()
        flash('Appointment deleted', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('doctor_dashboard'))


@app.route('/doctor/update-profile', methods=['GET', 'POST'])
def doctor_update_profile():
    """Update doctor profile"""
    if 'user_id' not in session or session['user_type'] != DOCTOR:
        flash('Please login first', 'warning')
        return redirect(url_for('doctor_login'))
    
    doctor = Doctor.query.get(session['user_id'])
    
    if request.method == 'POST':
        try:
            doctor.first_name = request.form.get('first_name')
            doctor.last_name = request.form.get('last_name')
            doctor.phone_no = request.form.get('phone_no')
            doctor.address = request.form.get('address')
            doctor.speciality = request.form.get('speciality')
            db.session.commit()
            flash('Profile updated successfully', 'success')
            return redirect(url_for('doctor_dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('doctor_update_profile.html', doctor=doctor)


@app.route('/doctor/logout')
def doctor_logout():
    """Doctor logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))


# ===== ADMIN ROUTES =====

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        admin = SuperAdmin.query.filter_by(username=username).first()
        
        if admin and admin.check_password(password):
            session['user_id'] = admin.id
            session['user_type'] = SUPER_ADMIN
            flash('Welcome, Admin!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password', 'danger')
            return redirect(url_for('admin_login'))
    
    return render_template('admin_login.html')


@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    if 'user_id' not in session or session['user_type'] != SUPER_ADMIN:
        flash('Please login first', 'warning')
        return redirect(url_for('admin_login'))
    
    pending_patients = Patient.query.filter_by(status=REG_PENDING).all()
    pending_doctors = Doctor.query.filter_by(status=REG_PENDING).all()
    approved_patients = Patient.query.filter_by(status=REG_APPROVED).all()
    approved_doctors = Doctor.query.filter_by(status=REG_APPROVED).all()
    
    return render_template('admin_dashboard.html', 
                         pending_patients=pending_patients, 
                         pending_doctors=pending_doctors,
                         approved_patients=approved_patients,
                         approved_doctors=approved_doctors)


@app.route('/admin/patient/<int:patient_id>/approve', methods=['POST'])
def approve_patient(patient_id):
    """Approve patient registration"""
    if 'user_id' not in session or session['user_type'] != SUPER_ADMIN:
        return redirect(url_for('admin_login'))
    
    patient = Patient.query.get(patient_id)
    if patient:
        try:
            patient.status = REG_APPROVED
            db.session.commit()
            flash(f'Patient {patient.first_name} approved', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/patient/<int:patient_id>/delete', methods=['POST'])
def delete_patient(patient_id):
    """Delete patient registration"""
    if 'user_id' not in session or session['user_type'] != SUPER_ADMIN:
        return redirect(url_for('admin_login'))
    
    patient = Patient.query.get(patient_id)
    if patient:
        try:
            db.session.delete(patient)
            db.session.commit()
            flash(f'Patient {patient.first_name} deleted', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/doctor/<int:doctor_id>/approve', methods=['POST'])
def approve_doctor(doctor_id):
    """Approve doctor registration"""
    if 'user_id' not in session or session['user_type'] != SUPER_ADMIN:
        return redirect(url_for('admin_login'))
    
    doctor = Doctor.query.get(doctor_id)
    if doctor:
        try:
            doctor.status = REG_APPROVED
            db.session.commit()
            flash(f'Doctor {doctor.first_name} approved', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/doctor/<int:doctor_id>/delete', methods=['POST'])
def delete_doctor(doctor_id):
    """Delete doctor registration"""
    if 'user_id' not in session or session['user_type'] != SUPER_ADMIN:
        return redirect(url_for('admin_login'))
    
    doctor = Doctor.query.get(doctor_id)
    if doctor:
        try:
            db.session.delete(doctor)
            db.session.commit()
            flash(f'Doctor {doctor.first_name} deleted', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
