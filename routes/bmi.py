from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_required
from utils.helpers import calculate_bmi, get_calorie_recommendations

bmi_bp = Blueprint('bmi', __name__)

@bmi_bp.route('/bmi', methods=['GET', 'POST'])
@login_required
def view_bmi():
    bmi_data = session.get('bmi_data', None)
    
    if request.method == 'POST':
        try:
            weight = float(request.form.get('weight', 0))
            height = float(request.form.get('height', 0))
            age = int(request.form.get('age', 25))
            gender = request.form.get('gender', 'male')
            activity = float(request.form.get('activity', 1.375))
            
            if weight <= 0 or height <= 0 or age <= 0:
                flash("Please enter positive values for weight, height, and age.", "warning")
                return redirect(url_for('bmi.view_bmi'))
                
            # Compute BMI
            bmi_val, bmi_cat = calculate_bmi(weight, height)
            
            # Compute calorie goals
            cal_rec = get_calorie_recommendations(weight, height, age, gender, activity)
            
            # Set default goal choice to maintenance if not set
            chosen_goal = "maintenance"
            
            # Compile data
            bmi_data = {
                "weight": weight,
                "height": height,
                "age": age,
                "gender": gender,
                "activity_multiplier": activity,
                "bmi": bmi_val,
                "category": bmi_cat,
                "bmr": cal_rec["bmr"],
                "tdee": cal_rec["tdee"],
                "goals": cal_rec["goals"],
                "chosen_goal": chosen_goal,
                "target_calories": cal_rec["goals"][chosen_goal]["calories"],
                "target_protein": cal_rec["goals"][chosen_goal]["protein_g"],
                "target_carbs": cal_rec["goals"][chosen_goal]["carbs_g"],
                "target_fat": cal_rec["goals"][chosen_goal]["fat_g"]
            }
            
            session['bmi_data'] = bmi_data
            flash("Calorie recommendations and BMI updated successfully!", "success")
            
        except ValueError:
            flash("Invalid input values. Please enter numbers.", "danger")
            
    return render_template('bmi.html', bmi_data=bmi_data)

@bmi_bp.route('/set_goal', methods=['POST'])
@login_required
def set_goal():
    bmi_data = session.get('bmi_data', None)
    if not bmi_data:
        flash("Please calculate your BMI first.", "warning")
        return redirect(url_for('bmi.view_bmi'))
        
    goal_choice = request.form.get('goal_choice', 'maintenance')
    if goal_choice in bmi_data["goals"]:
        bmi_data["chosen_goal"] = goal_choice
        bmi_data["target_calories"] = bmi_data["goals"][goal_choice]["calories"]
        bmi_data["target_protein"] = bmi_data["goals"][goal_choice]["protein_g"]
        bmi_data["target_carbs"] = bmi_data["goals"][goal_choice]["carbs_g"]
        bmi_data["target_fat"] = bmi_data["goals"][goal_choice]["fat_g"]
        
        session['bmi_data'] = bmi_data
        flash(f"Active goal set to: {goal_choice.replace('_', ' ').title()}", "success")
    else:
        flash("Invalid goal selection.", "danger")
        
    return redirect(url_for('bmi.view_bmi'))
