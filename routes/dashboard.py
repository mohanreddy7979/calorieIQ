from flask import Blueprint, render_template, redirect, url_for, session, request, flash
from flask_login import login_required, current_user
from database.connection import execute_query
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

def format_date_helper(m_date):
    if not m_date:
        return "", ""
    dt = None
    if isinstance(m_date, str):
        for fmt in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
            try:
                dt = datetime.strptime(m_date.strip(), fmt)
                break
            except ValueError:
                continue
    else:
        dt = m_date
        
    if dt:
        date_part = dt.strftime('%Y-%m-%d')
        date_str = dt.strftime('%b %d, %Y %I:%M %p')
    else:
        date_part = str(m_date).split(' ')[0]
        date_str = str(m_date)
    return date_part, date_str

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def view_dashboard():
    # Read date parameter
    selected_date_str = request.args.get('date', '').strip()
    try:
        if selected_date_str:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d')
        else:
            selected_date = datetime.today()
            selected_date_str = selected_date.strftime('%Y-%m-%d')
    except Exception:
        selected_date = datetime.today()
        selected_date_str = selected_date.strftime('%Y-%m-%d')
        
    # Fetch all meals for this user
    meals = execute_query(
        "SELECT id, food_name, calories, protein, carbs, fat, fiber, portion_size, date FROM meal_history WHERE user_id = %s ORDER BY date DESC",
        (current_user.id,),
        fetch=True
    )
    
    # Filter selected date's meals and calculate totals
    today_meals = []
    today_totals = {"calories": 0.0, "protein": 0.0, "carbs": 0.0, "fat": 0.0, "fiber": 0.0}
    
    for m in meals:
        date_part, date_str = format_date_helper(m['date'])
        m['date_str'] = date_str
        
        if date_part == selected_date_str:
            today_meals.append(m)
            today_totals["calories"] += m["calories"]
            today_totals["protein"] += m["protein"]
            today_totals["carbs"] += m["carbs"]
            today_totals["fat"] += m["fat"]
            today_totals["fiber"] += m["fiber"]
            
    # Round totals
    for k in today_totals:
        today_totals[k] = round(today_totals[k], 1)
        
    # Get user profile / BMI / Calorie targets from session
    bmi_data = session.get('bmi_data', None)
    
    # Calculate macro percentages for today's summary chart
    total_g = today_totals["protein"] + today_totals["carbs"] + today_totals["fat"]
    macro_pct = {"protein": 0, "carbs": 0, "fat": 0}
    if total_g > 0:
        macro_pct["protein"] = round((today_totals["protein"] / total_g) * 100)
        macro_pct["carbs"] = round((today_totals["carbs"] / total_g) * 100)
        macro_pct["fat"] = round((today_totals["fat"] / total_g) * 100)
        
    recent_meals = meals[:10]
    for rm in recent_meals:
        _, date_str = format_date_helper(rm['date'])
        rm['date_str'] = date_str
        
    # Date navigation parameters
    from datetime import timedelta
    prev_date_str = (selected_date - timedelta(days=1)).strftime('%Y-%m-%d')
    next_date_str = (selected_date + timedelta(days=1)).strftime('%Y-%m-%d')
    is_today = (selected_date_str == datetime.today().strftime('%Y-%m-%d'))
    selected_date_formatted = selected_date.strftime('%B %d, %Y')
    
    return render_template(
        'dashboard.html',
        today_meals=today_meals,
        today_totals=today_totals,
        macro_pct=macro_pct,
        bmi_data=bmi_data,
        recent_meals=recent_meals,
        selected_date_str=selected_date_str,
        selected_date_formatted=selected_date_formatted,
        prev_date_str=prev_date_str,
        next_date_str=next_date_str,
        is_today=is_today
    )

@dashboard_bp.route('/history')
@login_required
def view_history():
    meals = execute_query(
        "SELECT id, food_name, calories, protein, carbs, fat, fiber, portion_size, date FROM meal_history WHERE user_id = %s ORDER BY date DESC",
        (current_user.id,),
        fetch=True
    )
    for m in meals:
        _, date_str = format_date_helper(m['date'])
        m['date_str'] = date_str
            
    return render_template('history.html', meals=meals)

@dashboard_bp.route('/delete_meal/<int:meal_id>', methods=['POST'])
@login_required
def delete_meal(meal_id):
    execute_query(
        "DELETE FROM meal_history WHERE id = %s AND user_id = %s",
        (meal_id, current_user.id)
    )
    flash("Meal entry removed successfully.", "success")
    
    referrer = request.referrer
    if referrer and ('history' in referrer or 'dashboard' in referrer or 'view_history' in referrer):
        return redirect(referrer)
    return redirect(url_for('dashboard.view_dashboard'))

@dashboard_bp.route('/delete_multiple_meals', methods=['POST'])
@login_required
def delete_multiple_meals():
    meal_ids = request.form.getlist('meal_ids')
    if meal_ids:
        try:
            meal_ids = [int(i) for i in meal_ids]
            placeholders = ', '.join(['%s'] * len(meal_ids))
            query = f"DELETE FROM meal_history WHERE id IN ({placeholders}) AND user_id = %s"
            params = tuple(meal_ids) + (current_user.id,)
            execute_query(query, params)
            flash(f"Successfully removed {len(meal_ids)} logged items.", "success")
        except ValueError:
            flash("Invalid selection.", "danger")
    else:
        flash("No items selected for removal.", "info")
        
    referrer = request.referrer
    if referrer and ('history' in referrer or 'dashboard' in referrer or 'view_history' in referrer):
        return redirect(referrer)
    return redirect(url_for('dashboard.view_dashboard'))
