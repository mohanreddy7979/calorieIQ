import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, jsonify, session
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from detect_food import run_prediction_pipeline
from utils.helpers import generate_health_alerts
from database.connection import execute_query

analysis_bp = Blueprint('analysis', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@analysis_bp.route('/analyze', methods=['GET', 'POST'])
@login_required
def analyze_food():
    if request.method == 'POST':
        # Check if file is in request
        if 'food_image' not in request.files:
            flash("No file upload found.", "danger")
            return redirect(request.url)
            
        file = request.files['food_image']
        if file.filename == '':
            flash("No image selected.", "danger")
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            # Generate unique filename to avoid conflict
            ext = file.filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{ext}"
            
            # Ensure upload folder exists
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            
            filepath = os.path.join(upload_folder, unique_filename)
            file.save(filepath)
            
            try:
                # Run detection and classification pipeline
                detections, annotated_filename = run_prediction_pipeline(filepath)
                
                # Calculate combined totals
                total_nut = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0, "fiber": 0.0}
                for det in detections:
                    total_nut["calories"] += det["nutrition"]["calories"]
                    total_nut["protein"] += det["nutrition"]["protein"]
                    total_nut["carbs"] += det["nutrition"]["carbs"]
                    total_nut["fat"] += det["nutrition"]["fat"]
                    total_nut["fiber"] += det["nutrition"]["fiber"]
                    
                # Round values
                for k in total_nut:
                    total_nut[k] = round(total_nut[k], 1)
                    
                # Generate health warnings
                alerts = generate_health_alerts(
                    total_nut["calories"],
                    total_nut["protein"],
                    total_nut["carbs"],
                    total_nut["fat"],
                    total_nut["fiber"]
                )
                
                # Temporarily store in session to save upon user confirmation
                session['last_scan'] = {
                    "detections": detections,
                    "totals": total_nut,
                    "image_file": unique_filename,
                    "annotated_file": annotated_filename
                }
                
                return render_template(
                    'analyze.html',
                    image_file=unique_filename,
                    annotated_file=annotated_filename,
                    detections=detections,
                    totals=total_nut,
                    alerts=alerts,
                    ready_to_save=True
                )
            except Exception as e:
                flash(f"Inference failed: {e}", "danger")
                import traceback
                traceback.print_exc()
                return redirect(request.url)
        else:
            flash("Invalid file format. Allowed formats: PNG, JPG, JPEG, WEBP.", "danger")
            
    return render_template('analyze.html', ready_to_save=False)

@analysis_bp.route('/save_meal', methods=['POST'])
@login_required
def save_meal():
    scan_data = session.get('last_scan', None)
    if not scan_data:
        flash("No recent meal scan found to save.", "warning")
        return redirect(url_for('analysis.analyze_food'))
        
    try:
        detections = scan_data.get("detections", [])
        if not detections:
            flash("No food items were detected in the meal.", "warning")
            return redirect(url_for('analysis.analyze_food'))
            
        for det in detections:
            execute_query(
                "INSERT INTO meal_history (user_id, food_name, calories, protein, carbs, fat, fiber, portion_size) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (
                    current_user.id,
                    det["label"],
                    det["nutrition"]["calories"],
                    det["nutrition"]["protein"],
                    det["nutrition"]["carbs"],
                    det["nutrition"]["fat"],
                    det["nutrition"]["fiber"],
                    det["portion"]
                )
            )
            
        # Clear scan from session
        session.pop('last_scan', None)
        flash("Meal successfully logged to history!", "success")
        return redirect(url_for('dashboard.view_dashboard'))
    except Exception as e:
        flash(f"Failed to log meal: {e}", "danger")
        return redirect(url_for('analysis.analyze_food'))
