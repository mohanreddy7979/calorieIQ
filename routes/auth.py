import os
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user, UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database.connection import execute_query

auth_bp = Blueprint('auth', __name__)

class User(UserMixin):
    def __init__(self, id, username, email, profile_pic=None):
        self.id = id
        self.username = username
        self.email = email
        self.profile_pic = profile_pic

def get_user_by_id(user_id):
    row = execute_query("SELECT id, username, email, profile_pic FROM users WHERE id = %s", (user_id,), fetch=True, fetchone=True)
    if row:
        return User(row['id'], row['username'], row['email'], row.get('profile_pic', None))
    return None

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.view_dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return render_template('register.html')
            
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template('register.html')
            
        # Check if user already exists
        existing_user = execute_query("SELECT id FROM users WHERE username = %s OR email = %s", (username, email), fetch=True, fetchone=True)
        if existing_user:
            flash("Username or email already exists.", "danger")
            return render_template('register.html')
            
        # Create user
        hashed_password = generate_password_hash(password, method='scrypt')
        try:
            execute_query(
                "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                (username, email, hashed_password)
            )
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for('auth.login'))
        except Exception as e:
            flash(f"An error occurred: {e}", "danger")
            
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.view_dashboard'))
        
    if request.method == 'POST':
        username_or_email = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')
        
        if not username_or_email or not password:
            flash("Please enter both credentials.", "danger")
            return render_template('login.html')
            
        # Find user
        row = execute_query(
            "SELECT * FROM users WHERE username = %s OR email = %s",
            (username_or_email, username_or_email),
            fetch=True, fetchone=True
        )
        
        if row and check_password_hash(row['password'], password):
            user = User(row['id'], row['username'], row['email'], row.get('profile_pic', None))
            login_user(user)
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(url_for('dashboard.view_dashboard'))
        else:
            flash("Invalid credentials. Please try again.", "danger")
            
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))

@auth_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    if request.method == 'POST':
        print(f"DEBUG settings POST: form={dict(request.form)}, files={dict(request.files)}")
        action = request.form.get('action')
        
        if action == 'update_profile':
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            
            if not username or not email:
                flash("Username and Email are required.", "danger")
                return redirect(url_for('auth.settings'))
                
            # Check if new username is already taken by another user
            existing_username = execute_query(
                "SELECT id FROM users WHERE username = %s AND id != %s",
                (username, current_user.id),
                fetch=True, fetchone=True
            )
            if existing_username:
                flash("Username is already taken. Please choose another one.", "danger")
                return redirect(url_for('auth.settings'))
                
            # Check if new email is already in use by another user
            existing_email = execute_query(
                "SELECT id FROM users WHERE email = %s AND id != %s",
                (email, current_user.id),
                fetch=True, fetchone=True
            )
            if existing_email:
                flash("Email address is already in use by another account.", "danger")
                return redirect(url_for('auth.settings'))
                
            try:
                execute_query(
                    "UPDATE users SET username = %s, email = %s WHERE id = %s",
                    (username, email, current_user.id)
                )
                flash("Profile updated successfully!", "success")
            except Exception as e:
                flash(f"An error occurred: {e}", "danger")
                
        elif action == 'update_profile_pic':
            file = request.files.get('profile_pic')
            if not file or file.filename == '':
                flash("No file selected.", "danger")
                return redirect(url_for('auth.settings'))
                
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
            ext = file.filename.rsplit('.', 1)[-1].lower() if '.' in file.filename else ''
            if ext not in allowed_extensions:
                flash("Invalid file format. Allowed: PNG, JPG, JPEG, GIF, WEBP.", "danger")
                return redirect(url_for('auth.settings'))
                
            upload_folder = os.path.join('static', 'uploads', 'profile_pics')
            os.makedirs(upload_folder, exist_ok=True)
            
            filename = f"user_{current_user.id}.{ext}"
            filepath = os.path.join(upload_folder, filename)
            
            try:
                for existing_ext in allowed_extensions:
                    old_path = os.path.join(upload_folder, f"user_{current_user.id}.{existing_ext}")
                    if os.path.exists(old_path):
                        try:
                            os.remove(old_path)
                        except Exception:
                            pass
                
                file.save(filepath)
                db_path = f"uploads/profile_pics/{filename}"
                execute_query("UPDATE users SET profile_pic = %s WHERE id = %s", (db_path, current_user.id))
                current_user.profile_pic = db_path
                flash("Profile picture updated successfully!", "success")
            except Exception as e:
                flash(f"Error saving profile picture: {e}", "danger")
                
        elif action == 'update_password':
            current_pw = request.form.get('current_password', '')
            new_pw = request.form.get('new_password', '')
            confirm_pw = request.form.get('confirm_password', '')
            
            if not current_pw or not new_pw or not confirm_pw:
                flash("All password fields are required.", "danger")
                return redirect(url_for('auth.settings'))
                
            row = execute_query("SELECT password FROM users WHERE id = %s", (current_user.id,), fetch=True, fetchone=True)
            if not row or not check_password_hash(row['password'], current_pw):
                flash("Incorrect current password.", "danger")
                return redirect(url_for('auth.settings'))
                
            if new_pw != confirm_pw:
                flash("New passwords do not match.", "danger")
                return redirect(url_for('auth.settings'))
                
            hashed_password = generate_password_hash(new_pw, method='scrypt')
            try:
                execute_query("UPDATE users SET password = %s WHERE id = %s", (hashed_password, current_user.id))
                flash("Password updated successfully!", "success")
            except Exception as e:
                flash(f"An error occurred: {e}", "danger")
                
        return redirect(url_for('auth.settings'))
        
    return render_template('settings.html')
