<<<<<<< HEAD
# lifecare-health
Full-stack Flask application for managing doctor-patient appointments with super admin approval system.
=======
# LifeCare Health - Doctor-Patient Appointment System

A clean, understandable Flask application for managing doctor-patient appointments with super admin approval system.

## Project Structure

```
lifecare-health/
├── app.py                 # Main Flask application with all routes
├── models.py             # Database models (Patient, Doctor, SuperAdmin, Appointment)
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── healthcare.db         # SQLite database (auto-created)
├── templates/            # HTML templates
│   ├── base.html         # Base template with navigation
│   ├── index.html        # Home page
│   ├── patient_register.html
│   ├── patient_login.html
│   ├── patient_dashboard.html
│   ├── patient_update_profile.html
│   ├── doctor_register.html
│   ├── doctor_login.html
│   ├── doctor_dashboard.html
│   ├── doctor_update_profile.html
│   ├── admin_login.html
│   └── admin_dashboard.html
└── static/               # Static files
    └── style.css         # Styling
```

## Features

### Super Admin
- Approve/Reject patient registrations
- Approve/Reject doctor registrations
- Delete registered patients
- Delete registered doctors
- **Login:** username: `admin`, password: `admin123`

### Patients
- Register with validation
- Login with phone number
- Schedule appointments with doctors
- View appointment status
- Update profile information
- View all available doctors

### Doctors
- Register with unique Doctor ID
- Login with Doctor ID
- View appointment requests
- Approve or reject appointments
- Update profile information
- View speciality

## Installation & Setup

### 1. Prerequisites
- Python 3.7+
- pip (Python package manager)

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

The application will start on `http://localhost:5000`

## Database Models

### SuperAdmin
- `id` - Primary Key
- `username` - Unique username
- `password_hash` - Encrypted password
- `created_at` - Registration timestamp

### Patient
- `id` - Primary Key
- `first_name`, `last_name` - Name fields
- `date_of_birth` - DOB
- `phone_no` - Phone number (unique)
- `address` - Address
- `password_hash` - Encrypted password
- `status` - Registration status (pending, approved, deleted)
- `created_at`, `updated_at` - Timestamps

### Doctor
- `id` - Primary Key
- `first_name`, `last_name` - Name fields
- `date_of_birth` - DOB
- `phone_no` - Phone number (unique)
- `address` - Address
- `doctor_id` - Unique doctor ID
- `speciality` - Medical speciality
- `password_hash` - Encrypted password
- `status` - Registration status (pending, approved, deleted)
- `created_at`, `updated_at` - Timestamps

### Appointment
- `id` - Primary Key
- `patient_id` - Foreign key to Patient
- `doctor_id` - Foreign key to Doctor
- `appointment_date` - Date of appointment
- `appointment_time` - Time of appointment
- `reason` - Reason for visit
- `status` - Appointment status (pending, approved, deleted)
- `created_at`, `updated_at` - Timestamps

## Validation Rules

### Password Requirements
- Minimum 8 characters
- Must contain both numbers and alphabets
- Example: `Password123`

### Date Validation
- Cannot book appointments on past dates
- Only future dates are allowed

### Unique Constraints
- Patient phone numbers must be unique
- Doctor phone numbers must be unique
- Doctor IDs must be unique

## Key Routes

### Public Routes
- `/` - Home page
- `/patient/register` - Patient registration
- `/patient/login` - Patient login
- `/doctor/register` - Doctor registration
- `/doctor/login` - Doctor login
- `/admin/login` - Admin login

### Patient Routes
- `/patient/dashboard` - Patient dashboard
- `/patient/schedule-appointment` - POST: Schedule appointment
- `/patient/update-profile` - GET/POST: Update profile
- `/patient/logout` - Logout

### Doctor Routes
- `/doctor/dashboard` - Doctor dashboard
- `/doctor/appointment/<id>/approve` - POST: Approve appointment
- `/doctor/appointment/<id>/delete` - POST: Reject appointment
- `/doctor/update-profile` - GET/POST: Update profile
- `/doctor/logout` - Logout

### Admin Routes
- `/admin/dashboard` - Admin dashboard
- `/admin/patient/<id>/approve` - POST: Approve patient registration
- `/admin/patient/<id>/delete` - POST: Delete patient
- `/admin/doctor/<id>/approve` - POST: Approve doctor registration
- `/admin/doctor/<id>/delete` - POST: Delete doctor
- `/admin/logout` - Logout

## Security Features

✓ Password hashing using Werkzeug
✓ Session management for user authentication
✓ User type validation (patient, doctor, admin)
✓ CSRF protection ready (implement CSRF token in production)
✓ SQL injection prevention using SQLAlchemy ORM

## Styling

- Modern gradient background (purple/blue)
- Responsive grid layouts
- Clean card-based design
- Smooth animations and transitions
- Mobile-friendly (responsive design)

## Workflow Example

1. **Doctor Registration Flow:**
   - Doctor registers with details → Status: pending
   - Admin approves registration → Status: approved
   - Doctor can now login and receive appointment requests

2. **Patient Appointment Flow:**
   - Patient schedules appointment with approved doctor
   - Appointment created with status: pending
   - Doctor views pending appointments
   - Doctor approves/rejects appointment
   - Patient sees updated appointment status

3. **Admin Workflow:**
   - View pending registrations
   - Approve or delete registrations
   - Manage all users
   - View all approved doctors and patients

## Testing Credentials

### Admin
- Username: `admin`
- Password: `admin123`

### Test Patient Registration
- First Name: John
- Last Name: Doe
- DOB: 1990-01-01
- Phone: 9876543210
- Address: 123 Main St
- Password: Test@123

### Test Doctor Registration
- First Name: Jane
- Last Name: Smith
- DOB: 1985-05-15
- Phone: 9123456789
- Doctor ID: DOC001
- Speciality: Cardiology
- Password: Doctor@123
- Address: 456 Medical Center

## Future Enhancements

- Email notifications
- Video/Audio consultation
- Prescription management
- Medical history records
- Payment integration
- SMS notifications
- Advanced scheduling with availability calendar

## Troubleshooting

### Database issues
- Delete `healthcare.db` if exists and restart the app
- This will create a fresh database with default admin

### Port already in use
- Change port in `app.py`: `app.run(debug=True, host='0.0.0.0', port=5001)`

### Import errors
- Ensure all dependencies are installed: `pip install -r requirements.txt`

## Code Quality

- Clear comments and docstrings
- Organized route structure
- Separated concerns (models, routes, config)
- DRY principles followed
- Helper functions for common operations

---

**Created:** March 2026
**Version:** 1.0
**Status:** Production Ready
>>>>>>> 235a365 (Initial commit: LifeCare Health - Doctor-Patient Appointment System)
