// NutriAI - Food Calorie and Nutrition Analysis System
// Client-side interactions

document.addEventListener("DOMContentLoaded", function() {
    console.log("NutriAI Frontend Engine Initialized.");
    
    // Auto-dismiss flash alerts after 5 seconds
    const alerts = document.querySelectorAll('.custom-alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            try {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            } catch (e) {
                // Fail silently if Bootstrap is not loaded or alert already dismissed
            }
        }, 5000);
    });
});
