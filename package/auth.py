#Hospital Management System - Authentication Module
#Login system for Patient and Admin

from flask_restful import Resource, request
from package.model import conn
import json
from werkzeug.security import generate_password_hash, check_password_hash


class PatientLogin(Resource):
    """API for patient login"""

    def post(self):
        """Authenticate patient with email and password"""
        
        loginInput = request.get_json(force=True)
        pat_email = loginInput.get('pat_email')
        pat_password = loginInput.get('pat_password')
        
        if not pat_email or not pat_password:
            return {'status': 'error', 'message': 'Email and password required'}, 400
        
        # Check if patient exists
        patient = conn.execute(
            "SELECT pat_id, pat_first_name, pat_last_name, pat_email, pat_password FROM patient WHERE pat_email=?",
            (pat_email,)
        ).fetchone()
        
        if not patient:
            return {'status': 'error', 'message': 'Patient not found'}, 401
        
        # Verify password
        if not check_password_hash(patient['pat_password'], pat_password):
            return {'status': 'error', 'message': 'Invalid password'}, 401
        
        return {
            'status': 'success',
            'message': 'Login successful',
            'user_id': patient['pat_id'],
            'user_type': 'patient',
            'name': f"{patient['pat_first_name']} {patient['pat_last_name']}",
            'email': patient['pat_email']
        }, 200


class PatientRegister(Resource):
    """API for patient registration"""

    def post(self):
        """Register a new patient"""
        
        registerInput = request.get_json(force=True)
        pat_first_name = registerInput.get('pat_first_name')
        pat_last_name = registerInput.get('pat_last_name')
        pat_email = registerInput.get('pat_email')
        pat_password = registerInput.get('pat_password')
        pat_insurance_no = registerInput.get('pat_insurance_no')
        pat_ph_no = registerInput.get('pat_ph_no')
        pat_address = registerInput.get('pat_address')
        
        # Validate input
        if not all([pat_first_name, pat_last_name, pat_email, pat_password, pat_ph_no, pat_address]):
            return {'status': 'error', 'message': 'All fields are required'}, 400
        
        # Check if email already exists
        existing_patient = conn.execute(
            "SELECT pat_id FROM patient WHERE pat_email=?",
            (pat_email,)
        ).fetchone()
        
        if existing_patient:
            return {'status': 'error', 'message': 'Email already registered'}, 409
        
        try:
            # Hash password
            hashed_password = generate_password_hash(pat_password)
            
            # Insert new patient
            pat_id = conn.execute(
                '''INSERT INTO patient(pat_first_name, pat_last_name, pat_email, pat_password, 
                   pat_insurance_no, pat_ph_no, pat_address)
                   VALUES(?, ?, ?, ?, ?, ?, ?)''',
                (pat_first_name, pat_last_name, pat_email, hashed_password, pat_insurance_no, pat_ph_no, pat_address)
            ).lastrowid
            conn.commit()
            
            return {
                'status': 'success',
                'message': 'Registration successful',
                'pat_id': pat_id
            }, 201
        except Exception as e:
            return {'status': 'error', 'message': str(e)}, 500


class AdminLogin(Resource):
    """API for admin login"""

    def post(self):
        """Authenticate admin with username and password"""
        
        loginInput = request.get_json(force=True)
        admin_username = loginInput.get('admin_username')
        admin_password = loginInput.get('admin_password')
        
        if not admin_username or not admin_password:
            return {'status': 'error', 'message': 'Username and password required'}, 400
        
        # Check if admin exists
        admin = conn.execute(
            "SELECT admin_id, admin_name, admin_username, admin_password FROM admin WHERE admin_username=?",
            (admin_username,)
        ).fetchone()
        
        if not admin:
            return {'status': 'error', 'message': 'Admin not found'}, 401
        
        # Verify password
        if not check_password_hash(admin['admin_password'], admin_password):
            return {'status': 'error', 'message': 'Invalid password'}, 401
        
        return {
            'status': 'success',
            'message': 'Admin login successful',
            'user_id': admin['admin_id'],
            'user_type': 'admin',
            'name': admin['admin_name'],
            'username': admin['admin_username']
        }, 200


class AdminRegister(Resource):
    """API for admin registration (should be restricted in production)"""

    def post(self):
        """Register a new admin - restrict this in production"""
        
        registerInput = request.get_json(force=True)
        admin_name = registerInput.get('admin_name')
        admin_username = registerInput.get('admin_username')
        admin_password = registerInput.get('admin_password')
        admin_email = registerInput.get('admin_email')
        
        # Validate input
        if not all([admin_name, admin_username, admin_password, admin_email]):
            return {'status': 'error', 'message': 'All fields are required'}, 400
        
        # Check if username already exists
        existing_admin = conn.execute(
            "SELECT admin_id FROM admin WHERE admin_username=?",
            (admin_username,)
        ).fetchone()
        
        if existing_admin:
            return {'status': 'error', 'message': 'Username already exists'}, 409
        
        try:
            # Hash password
            hashed_password = generate_password_hash(admin_password)
            
            # Insert new admin
            admin_id = conn.execute(
                '''INSERT INTO admin(admin_name, admin_username, admin_password, admin_email)
                   VALUES(?, ?, ?, ?)''',
                (admin_name, admin_username, hashed_password, admin_email)
            ).lastrowid
            conn.commit()
            
            return {
                'status': 'success',
                'message': 'Admin registration successful',
                'admin_id': admin_id
            }, 201
        except Exception as e:
            return {'status': 'error', 'message': str(e)}, 500


class Logout(Resource):
    """API for logout (client-side session management)"""

    def post(self):
        """Handle logout"""
        return {
            'status': 'success',
            'message': 'Logged out successfully'
        }, 200
