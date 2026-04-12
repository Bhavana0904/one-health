# ONE HEALTH - Digital Health Records System

A centralized digital health record management system built with Flask, designed for medical professionals and patients to securely manage and access medical records.

## Features

### For Medical Professionals (Doctors)
- Secure registration with Medical License ID verification
- Patient search by phone number
- Add new medical records (diagnosis, prescription, clinical notes)
- View complete patient medical history
- Professional dashboard with intuitive interface

### For Patients
- Quick registration with phone number
- Secure login system
- View personal medical history in chronological order
- Access to personal health information (blood group, allergies)
- Clean, read-only interface for medical records

## Tech Stack

- **Backend**: Python 3, Flask
- **Database**: SQLite (zero-config setup)
- **ORM**: Flask-SQLAlchemy
- **Authentication**: Flask-Login with Werkzeug password hashing
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **UI Theme**: Medical-themed responsive design

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Application
```bash
python app.py
```

The application will automatically:
- Create the SQLite database (`one_health.db`) if it doesn't exist
- Initialize all required database tables
- Start the Flask development server on `http://localhost:5000`

## Database Schema

### Doctor Model
- `id`: Primary key
- `name`: Doctor's full name
- `email`: Unique email address (for login)
- `password_hash`: Securely hashed password
- `medical_license_id`: Unique medical license identifier

### Patient Model
- `id`: Primary key
- `name`: Patient's full name
- `phone_number`: Unique phone number (for login)
- `password_hash`: Securely hashed password
- `blood_group`: Patient's blood group (optional)
- `allergies`: Known allergies (optional)

### MedicalRecord Model
- `id`: Primary key
- `patient_id`: Foreign key to Patient
- `doctor_id`: Foreign key to Doctor
- `date`: Timestamp of record creation
- `diagnosis`: Medical diagnosis (required)
- `prescription`: Prescription details (optional)
- `clinical_notes`: Additional clinical notes (optional)

## Application Routes

### Authentication Routes
- `/` - Landing page with role selection
- `/doctor/register` - Doctor registration
- `/doctor/login` - Doctor login
- `/patient/register` - Patient registration
- `/patient/login` - Patient login
- `/logout` - Logout for both roles

### Dashboard Routes
- `/doctor/dashboard` - Doctor dashboard (protected)
- `/doctor/search_patient` - Search patient by phone number
- `/doctor/add_record/<patient_id>` - Add medical record for patient
- `/patient/dashboard` - Patient dashboard (protected)

## Security Features

- Password hashing using Werkzeug's secure algorithms
- Session management with Flask-Login
- Role-based access control
- CSRF protection with Flask's built-in security
- Input validation and sanitization
- SQL injection prevention through SQLAlchemy ORM

## Usage Instructions

### For Doctors
1. Click "Register New Doctor" on the landing page
2. Fill in your details including Medical License ID
3. Login with your email and password
4. Search patients by their phone number
5. View patient history and add new medical records

### For Patients
1. Click "Register New Patient" on the landing page
2. Fill in your details (phone number will be your login ID)
3. Login with your phone number and password
4. View your complete medical history in chronological order

## File Structure

```
ONE HEALTH REVISED(2)/
├── app.py                 # Main Flask application
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── one_health.db          # SQLite database (auto-created)
├── templates/             # HTML templates
│   ├── index.html         # Landing page
│   ├── auth.html          # Authentication forms
│   ├── doctor_dashboard.html  # Doctor interface
│   └── patient_dashboard.html # Patient interface
└── static/                # Static assets
    └── style.css          # Custom styles
```

## Development Notes

- The database starts completely empty - no hardcoded users
- All user data is dynamically added through registration
- The system uses SQLite for zero-configuration deployment
- Bootstrap 5 ensures responsive design across all devices
- Medical-themed UI with professional color scheme

## Future Enhancements

- PDF export for medical records
- Email notifications for appointments
- Doctor appointment scheduling
- Lab results integration
- Mobile app development
- Prescription refill reminders
- Multi-language support

## License

This project is for educational and demonstration purposes. Please ensure compliance with healthcare data regulations (HIPAA, GDPR, etc.) in production environments.

## Support

For technical support or questions about the system, please refer to the code documentation or contact the development team.
