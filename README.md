# 🥗 CalorieIQ — AI-Powered Food Calorie & Nutrition Analysis System

[![Python](https://img.shields.io/badge/python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/flask-%23000.svg?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-%23FF6F00.svg?style=flat&logo=TensorFlow&logoColor=white)](https://www.tensorflow.org/)
[![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8-green.svg)](https://github.com/ultralytics/ultralytics)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**CalorieIQ** is a premium, deep-learning-powered web application built with **Python (Flask)**, **TensorFlow (Keras)**, **MySQL/SQLite**, and **HTML5/CSS3/JavaScript**. The application enables users to track their diet visually, upload meals for instant portion-controlled nutrition logs, calculate BMI, manage personal goals, and control profile/account settings.

> 💡 **New to CalorieIQ?** Refer to our step-by-step onboarding walkthrough in the [Guide Me File](file:///m:/ML/guide_me.md).

---

## 🚀 Key Features

### 1. 🧠 AI Single-Item Focus Detection & Classification
* **Single-Item Bounding Box Focus**: Specifically isolates the **main dish/item** in the image (by selecting the single largest bounding box candidate), eliminating background clutter.
* **Granular Classification**: Employs a transfer-learning-based **MobileNetV2 CNN** trained directly on diverse food categories.
* **YOLOv8 Fallback**: Leverages pre-trained YOLOv8 weights for food group detection.
* **Proven Performance**: Successfully completed 10 epochs of training, achieving a validation accuracy of **99.05%** and a validation loss of **0.0348**. The model checkpoint is saved under `models/food_classifier.h5`.

### 2. 📊 BMI & Mifflin-St Jeor Target Goals
* **BMI Metric Calculator**: Instantly computes BMI score and categories (Underweight, Normal, Overweight, Obese).
* **Calorie Budget Allocation**: Uses the Mifflin-St Jeor equation to compute daily targets for **Weight Loss**, **Maintenance**, or **Muscle Gain**.
* **High-Protein Targeting**: Strictly enforces protein targets using the weight-based formula: `protein_target = weight * 2.0` grams/day.

### 3. 🛡️ Account & Profile Settings
* **Backend Uniqueness Checks**: Prevents duplicate usernames or emails with clean warning dialogs.
* **Secure Hashing**: Password security utilizes modern Scrypt-based hashing.
* **Avatar Upload & Cache Busting**: Enables custom profile pictures with immediate caching updates via built-in query parameter strings (`?t=<timestamp>`).

### 4. 🗄️ Dual-Engine Database Fallback
* Automatically initiates local SQLite database connections (`calorie_tracker.db`) when local MySQL servers are offline or environment variables are not found—requiring **zero configurations** to run out of the box.
* **MySQL Cursor Buffering**: Utilizes buffered cursors (`buffered=True`) on MySQL connections to prevent cursor synchronization issues (such as "Unread result found" exceptions) during concurrent or rapid database calls.

### 5. 🗑️ Bulk History Management
* Allows users to delete dietary records individually or select multiple records using a master checkbox to batch-delete records via a dynamic floating deletion button.

---

## 📂 Project Structure

```
CalorieIQ/
│
├── dataset/                    # Generated synthetic images for CNN classifier training
├── models/                     # Saved classification weights (.h5)
├── static/
│   ├── css/
│   │   └── style.css           # Premium dark-theme glassmorphism styles
│   ├── js/
│   │   └── main.js            # General page transition script
│   ├── uploads/                # Directory for uploaded and annotated food images
│   │   └── profile_pics/      # Directory for user profile pictures
│   └── logo.png                # CalorieIQ branding logo
│
├── templates/
│   ├── base.html               # Main base template containing sidebar & live clock
│   ├── login.html              # Custom account sign-in card
│   ├── register.html           # New user signup card
│   ├── dashboard.html          # Graphical statistics & daily logs
│   ├── settings.html           # Profile settings, avatar upload, and password change
│   ├── analyze.html            # Drag-and-drop scanner, annotations, and alerts
│   ├── bmi.html                # BMI calculator form & recommended goal selector
│   └── history.html            # Comprehensive logs of all database scans
│
├── routes/
│   ├── auth.py                 # User signup, settings, and logins
│   ├── dashboard.py            # Daily aggregations, logs, and bulk deletions
│   ├── analysis.py             # Inference calling & meal logging
│   └── bmi.py                  # BMI calculations & goals
│
├── utils/
│   └── helpers.py              # Calorie algorithms, BMI categories, and health tips
│
├── database/
│   ├── connection.py           # Database loader, schema initializations, and alterations
│   └── schema.sql              # MySQL database tables
│
├── app.py                      # Main Flask application entrypoint
├── train_model.py              # CNN classifier training & YOLO dataset setup
├── detect_food.py              # YOLOv8 + CNN inference logic focusing on main item
├── nutrition.csv               # Calorie & nutrient reference dataset
├── requirements.txt            # Python dependencies
├── guide_me.md                 # Detailed step-by-step user onboarding & developer guide
├── project_report.md           # Comprehensive academic and technical project report
├── presentation.html           # Interactive HTML slide deck for project presentation
└── README.md                   # Installation & setup guide
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
* Python 3.8 to 3.11 installed.
* MySQL server (optional; SQLite fallback is fully automated).

### 2. Install Dependencies
Open your terminal in the root project folder and run:
```bash
pip install -r requirements.txt
```

### 3. Setup Database (Optional MySQL)
To use MySQL instead of SQLite, declare the following system environment variables:
```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=calorie_tracker
```
The application will automatically read these variables, construct the database schema on startup, and import reference nutrition metrics.

---

## 🚀 Running the Application

Start the local development server:
```bash
python app.py
```

Once running, navigate to:
👉 **[http://localhost:5000](http://localhost:5000)**

### First-Time Walkthrough
1. **Create an Account**: Register a new user profile.
2. **Set Fitness Goal**: Go to **BMI & Goals**, fill in your details, and select a goal.
3. **Analyze a Meal**: Upload a food photo in the **Analyze Food** tab to view predicted macros and health alerts.
4. **Track History**: Check the **Dashboard** and **Meal History** logs to view or bulk-manage meal entries.

For an extensive step-by-step guide with diagrams and deep-dive explanations, check out [guide_me.md](file:///m:/ML/guide_me.md).

---

## 🗄️ Database Inspection

CalorieIQ supports both SQLite (default) and MySQL. Here is how you can inspect the database tables and logged data:

### Option A: Inspecting the Default SQLite Database (`calorie_tracker.db`)

If you are running the application with zero configuration, the database is stored in a local SQLite file named `calorie_tracker.db` in the project root.

1. **Using SQLite Command Line Tool**:
   Open a terminal in the project root and run:
   ```bash
   sqlite3 calorie_tracker.db
   ```
   Once in the SQLite prompt, you can run:
   * `.tables` — List all tables (`users`, `meal_history`, `nutrition`).
   * `SELECT * FROM users;` — View registered users.
   * `SELECT * FROM meal_history;` — View logged food entries.
   * `.exit` — Exit the prompt.

2. **Using a Visual Editor (Recommended)**:
   * Install the **SQLite Viewer** or **SQLite3 Editor** extension in VS Code to click and open `calorie_tracker.db` directly inside your editor.
   * Alternatively, use **DB Browser for SQLite** (a lightweight GUI tool) to browse tables and execute SQL queries visually.

### Option B: Inspecting the MySQL Database

If you have configured MySQL environment variables (`DB_HOST`, etc.):

1. **Using MySQL Command Line**:
   ```bash
   mysql -u root -p
   ```
   After entering your password, execute:
   ```sql
   USE calorie_tracker;
   SHOW TABLES;
   SELECT * FROM meal_history;
   ```
2. **Using a MySQL GUI Application (e.g., MySQL Workbench, DBeaver, phpMyAdmin)**:
   * **Connect to Server**: Open MySQL Workbench. Click the `+` icon to add a new connection or select an existing connection (e.g., Connection Name: `CalorieIQ`, Host: `127.0.0.1`, Port: `3306`, Username: `root`).
   * **Select Database**: In the left-hand **Navigator** sidebar under the **Schemas** tab, double-click `calorie_tracker` to select it.
   * **Browse Tables**: Expand the `Tables` folder to see `users`, `meal_history`, and `nutrition`.
   * **View Data**: Right-click on any table (e.g., `meal_history`) and select **Select Rows - Limit 1000** to display all logged meal items, portion multipliers, and daily targets directly in the results grid.

---

## 📝 License
This project is licensed under the MIT License - see the LICENSE file for details.
