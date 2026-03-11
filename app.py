import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# Initialize app and configuration
import os
app = Flask(__name__, template_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'templates'), static_folder=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'static'))
# Secret key for flash messages and session security
app.config['SECRET_KEY'] = 'hexavia_secret_dev_key'

# Setup SQLite database
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'hexavia.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)

# =======================
# Database Models
# =======================

class StudentRegistration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    year_of_student = db.Column(db.String(50), nullable=False)  # e.g., "Angkatan 2023"
    phone_number = db.Column(db.String(20), nullable=False)
    year_of_study = db.Column(db.String(20), nullable=False)    # e.g., "Year 1"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<StudentRegistration {self.full_name}>'

class TalentSignup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    phone_number = db.Column(db.String(20), nullable=False)
    role = db.Column(db.String(50), nullable=False)             # e.g., "Finance", "Creative Design"
    skills_description = db.Column(db.Text, nullable=False)     # e.g., "Strategic thinking for M&A"
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<TalentSignup {self.full_name}>'

# =======================
# Application Routes
# =======================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/organization')
def organization():
    return render_template('organization.html')

@app.route('/careers', methods=['GET', 'POST'])
def careers():
    if request.method == 'POST':
        form_type = request.form.get('form_type')
        
        if form_type == 'student_registration':
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            year_of_student = request.form.get('year_of_student')
            phone_number = request.form.get('phone_number')
            year_of_study = request.form.get('year_of_study')
            
            # Simple validation to check for existing email
            existing_student = StudentRegistration.query.filter_by(email=email).first()
            if existing_student:
                flash("Email already registered for student registration.", "error")
                return redirect(url_for('careers'))
                
            new_student = StudentRegistration(
                full_name=full_name,
                email=email,
                year_of_student=year_of_student,
                phone_number=phone_number,
                year_of_study=year_of_study
            )
            db.session.add(new_student)
            db.session.commit()
            flash("Student Registration successful!", "success")
            
        elif form_type == 'talent_signup':
            full_name = request.form.get('full_name')
            email = request.form.get('email')
            phone_number = request.form.get('phone_number')
            role = request.form.get('role')
            skills_description = request.form.get('skills_description')
            
            existing_talent = TalentSignup.query.filter_by(email=email).first()
            if existing_talent:
                flash("Email already registered for talent signup.", "error")
                return redirect(url_for('careers'))
            
            new_talent = TalentSignup(
                full_name=full_name,
                email=email,
                phone_number=phone_number,
                role=role,
                skills_description=skills_description
            )
            db.session.add(new_talent)
            db.session.commit()
            flash("Talent Signup successful!", "success")
            
        return redirect(url_for('careers'))
        
    return render_template('careers.html')

@app.route('/admin')
def admin_dashboard():
    # Fetch all records from the database
    students = StudentRegistration.query.order_by(StudentRegistration.created_at.desc()).all()
    talents = TalentSignup.query.order_by(TalentSignup.created_at.desc()).all()
    
    return render_template('admin_dashboard.html', students=students, talents=talents)

if __name__ == '__main__':
    # Ensure database tables are created before starting the app
    with app.app_context():
        db.create_all()
    app.run(debug=True)
