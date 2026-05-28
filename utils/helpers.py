import os

def calculate_bmi(weight_kg, height_cm):
    """Calculates Body Mass Index (BMI) and returns category."""
    if height_cm <= 0 or weight_kg <= 0:
        return 0, "Unknown"
    
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    bmi = round(bmi, 1)
    
    if bmi < 18.5:
        category = "Underweight"
    elif 18.5 <= bmi < 25.0:
        category = "Normal Weight"
    elif 25.0 <= bmi < 30.0:
        category = "Overweight"
    else:
        category = "Obese"
        
    return bmi, category

def get_calorie_recommendations(weight_kg, height_cm, age=25, gender='male', activity_multiplier=1.375):
    """
    Calculates BMR and TDEE, then provides calorie targets for different goals.
    Activity multiplier defaults to 1.375 (Lightly Active).
    """
    # Mifflin-St Jeor Equation
    if gender.lower() == 'male':
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
        
    tdee = bmr * activity_multiplier
    
    loss_target = round(tdee - 500)
    maintain_target = round(tdee)
    gain_target = round(tdee + 300)
    
    # Floor targets to avoid negative/unhealthy numbers
    loss_target = max(1200, loss_target)
    maintain_target = max(1500, maintain_target)
    gain_target = max(1800, gain_target)
    
    return {
        "bmr": round(bmr),
        "tdee": round(tdee),
        "goals": {
            "weight_loss": {
                "calories": loss_target,
                "protein_g": round(weight_kg * 2.0),
                "carbs_g": round((loss_target * 0.45) / 4),
                "fat_g": round((loss_target * 0.25) / 9),
                "desc": "Calorie deficit to promote fat loss while preserving muscle."
            },
            "maintenance": {
                "calories": maintain_target,
                "protein_g": round(weight_kg * 2.0),
                "carbs_g": round((maintain_target * 0.50) / 4),
                "fat_g": round((maintain_target * 0.25) / 9),
                "desc": "Balances energy intake with output to maintain current body weight."
            },
            "muscle_gain": {
                "calories": gain_target,
                "protein_g": round(weight_kg * 2.0),
                "carbs_g": round((gain_target * 0.50) / 4),
                "fat_g": round((gain_target * 0.20) / 9),
                "desc": "Calorie surplus combined with high protein intake to support muscle synthesis."
            }
        }
    }

def generate_health_alerts(calories, protein, carbs, fat, fiber):
    """
    Analyzes meal nutrition facts and generates appropriate health alerts.
    """
    alerts = []
    
    # 1. High Sugar / Carbs Alert
    if carbs > 75:
        alerts.append({
            "type": "warning",
            "message": "High Carbohydrates Detected!",
            "details": f"This meal contains {round(carbs)}g of carbs. Consider balancing it with fiber or protein to prevent blood sugar spikes."
        })
        
    # 2. High Oil / Fat Alert
    if fat > 25:
        alerts.append({
            "type": "warning",
            "message": "High Fat / Oil Content!",
            "details": f"This meal contains {round(fat)}g of fat. Excessive oil or saturated fat intake can impact cardiovascular health."
        })
        
    # 3. Excess Calories Alert
    if calories > 800:
        alerts.append({
            "type": "danger",
            "message": "Calorie Dense Meal!",
            "details": f"At {round(calories)} kcal, this single meal represents a significant portion of your daily budget. Exercise portion control."
        })
        
    # 4. Low Protein Warning (in substantial meals)
    if calories > 400 and protein < 10:
        alerts.append({
            "type": "info",
            "message": "Low Protein Content",
            "details": f"This {round(calories)} kcal meal only has {round(protein)}g of protein. Adding paneer, eggs, chicken, or lentils would improve muscle synthesis and satiety."
        })
        
    # 5. High Fiber Boost (positive alert)
    if fiber > 8:
        alerts.append({
            "type": "success",
            "message": "Excellent Fiber Source!",
            "details": f"With {round(fiber)}g of fiber, this meal supports digestive health, slows glucose absorption, and keeps you full longer."
        })
        
    return alerts
