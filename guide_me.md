# 📖 CalorieIQ — Step-by-Step User & Developer Guide

Welcome to the **CalorieIQ** onboarding and technical reference manual. This guide is designed to take you from a fresh installation to running deep learning food classification and customizing the codebase.

---

## 📌 Table of Contents
1. [🚀 Quick Start (Running the App)](#-quick-start-running-the-app)
2. [👤 User Onboarding & Feature Walkthrough](#-user-onboarding--feature-walkthrough)
   - [Step 1: Registration & Login](#step-1-registration--login)
   - [Step 2: BMI Calculation & Target Calories](#step-2-bmi-calculation--target-calories)
   - [Step 3: Food Scanner & Inference](#step-3-food-scanner--inference)
   - [Step 4: Dashboard & Bulk Management](#step-4-dashboard--bulk-management)
   - [Step 5: Profile & Avatar Setup](#step-5-profile--avatar-setup)
3. [💻 Developer & Architecture Guide](#-developer--architecture-guide)
   - [App Initialization & Database Fallback](#app-initialization--database-fallback)
   - [File Routing & Blueprints](#file-routing--blueprints)
   - [Nutrition Reference Database](#nutrition-reference-database)
   - [Academic & Presentation Resources](#academic--presentation-resources)
4. [🧠 Machine Learning Training Pipelines](#-machine-learning-training-pipelines)
   - [MobileNetV2 CNN Image Classification](#mobilenetv2-cnn-image-classification)
   - [YOLOv8 Object Detection](#yolov8-object-detection)
5. [🔧 Troubleshooting & FAQ](#-troubleshooting--faq)

---

## 🚀 Quick Start (Running the App)

Follow these simple steps to run CalorieIQ locally on your Windows machine.

### 1. Set Up Virtual Environment
Using a virtual environment prevents package conflicts. Run the following commands in your PowerShell/Command Prompt:
```bash
# Navigate to project root
cd m:\ML

# Create a virtual environment named 'venv'
python -m venv venv

# Activate the virtual environment
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Windows CMD:
.\venv\Scripts\activate.bat
```

### 2. Install Dependencies
Install all required libraries, including Flask, OpenCV, TensorFlow, and Ultralytics:
```bash
pip install -r requirements.txt
```

### 3. Start the Flask Application
Run the main startup script:
```bash
python app.py
```
Upon startup, the console will indicate if a local MySQL instance is active. If not, it automatically spins up or connects to the local SQLite database (`calorie_tracker.db`) in the root directory.

* Access the web application at: **[http://localhost:5000](http://localhost:5000)**

---

## 👤 User Onboarding & Feature Walkthrough

Follow this workflow to experience all that CalorieIQ has to offer.

### Step 1: Registration & Login
1. Click **Sign Up** on the login page.
2. Enter a unique username, email, and password.
3. The system validates uniqueness constraints. If your username or email is already taken, a warning alert will notify you.
4. Sign in with your newly created credentials.

### Step 2: BMI Calculation & Target Calories
1. Navigate to the **BMI & Goals** tab from the sidebar.
2. Enter your height (cm), weight (kg), age, and activity level.
3. Select your Goal:
   - **Weight Loss**: Lowers daily calorie budget.
   - **Maintenance**: Balance budget.
   - **Muscle Gain**: High calorie budget.
4. Click **Calculate**. CalorieIQ computes:
   - Your BMI and category (Underweight, Normal, Overweight, Obese).
   - Your target calorie intake using the **Mifflin-St Jeor Equation**.
   - Your protein requirement strictly calculated as `weight (kg) * 2.0` grams.
5. Click **Save Goal** to persist these targets to your dashboard.

### Step 3: Food Scanner & Inference
1. Go to the **Analyze Food** scanner page.
2. Drag and drop or upload an image of a food item.
3. The AI model processes the image and:
   - Selects the **main focal item** (the single largest candidate bounding box).
   - Classifies it using the custom **MobileNetV2 CNN** or YOLOv8 fallback.
   - Estimates portion size (Small, Medium, Large) based on bounding box ratio relative to the image size.
   - Computes nutrition facts scaled according to the portion size.
4. Review **Health Warnings/Alerts** if the meal is high in carbs, fats, or calories.
5. Click **Save Meal Log** to persist this item to your database records.

### Step 4: Dashboard & Bulk Management
1. View your **Dashboard** to see your progress ring, calorie deficit indicators, and macronutrient charts (Carbs, Protein, Fat, Fiber).
2. Go to **Meal History** to see all historic logs.
3. To delete logs:
   - Click individual checkboxes.
   - Or click the **Select All** checkbox at the top.
   - A floating red deletion button will appear. Click it to instantly remove logs in bulk and update metrics.

### Step 5: Profile & Avatar Setup
1. Go to **Settings**.
2. Upload a custom profile picture (avatar).
3. The system updates your picture in the sidebar. We use **Cache-Busting Query Parameters** (`?t=<timestamp>`) so the new avatar displays instantly without needing a browser hard-refresh.

---

## 💻 Developer & Architecture Guide

```mermaid
graph TD
    A[User Client Browser] <-->|HTTP Requests| B[app.py Entrypoint]
    B <--> C[Blueprints / Routes]
    C -->|Authentication| D[routes/auth.py]
    C -->|Dashboard Metrics| E[routes/dashboard.py]
    C -->|Food Scanner & ML| F[routes/analysis.py]
    C -->|BMI Calculator| G[routes/bmi.py]
    F <-->|Inference| H[detect_food.py]
    H <-->|Loads CNN Model| I[models/food_classifier.h5]
    H <-->|Loads YOLOv8| J[yolov8n.pt]
    C <-->|Database Executions| K[database/connection.py]
    K <-->|Reads/Writes| L[(calorie_tracker.db / MySQL)]
```

### App Initialization & Database Fallback
The `app.py` script starts the Flask server and registers four main blueprints.
During start, `database/connection.py` checks for environment variables:
* If `DB_HOST`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` are defined, it connects to a **MySQL** server.
* If any of those variables are missing, or connection attempts fail, it logs a warning and seamlessly binds to local **SQLite** (`calorie_tracker.db`).

*Note for MySQL connections:* The database wrapper utilizes buffered cursors (`buffered=True`) on MySQL connections to prevent "Unread result found" exceptions when multiple queries are executed sequentially.

### File Routing & Blueprints
* **`routes/auth.py`**: Handles user creation, password changes (hashing is secured via `scrypt`), and profile photo uploads.
* **`routes/dashboard.py`**: Aggregates daily nutrient intake sums, compares them to target goals, and exposes the bulk meal deletion endpoints.
* **`routes/analysis.py`**: Interacts with the vision pipeline. Uploaded images are passed to `detect_food.py`.
* **`routes/bmi.py`**: Implements Mifflin-St Jeor calculations.

### Nutrition Reference Database
`nutrition.csv` acts as the seed data. It contains macronutrients (Calories, Protein, Carbs, Fat, Fiber) per standard serving (100g) for 37+ food categories, including traditional foods like *Dosa, Idli, Biryani, Chapati, Poha, Upma, Paneer Curry, Dal, Butter Naan*, etc. These values are automatically loaded into the database during initialization.

### Academic & Presentation Resources
To assist with project presentations and academic evaluations, the following files are available in the project root:
* **`project_report.md`**: A comprehensive academic/technical report describing the architecture, model parameters, portion size scale formulas, database connection fallback, and testing results.
* **`presentation.html`**: A fully styled, responsive, dark-themed HTML slide deck. Open this file in any web browser to run a structured project presentation of CalorieIQ's features and technical details.

---

## 🧠 Machine Learning Training Pipelines

CalorieIQ uses a hybrid model schema:
1. **YOLOv8** is utilized for bounding box region proposal.
2. **MobileNetV2** (Keras) performs high-granularity food category classification.

### MobileNetV2 CNN Image Classification
We use Transfer Learning on top of Google's MobileNetV2 network.
* **Script**: `train_model.py`
* **Features**:
  - Automatically generates a synthetic image dataset in `dataset/train` and `dataset/val` if no custom dataset is uploaded.
  - Implements `ImageDataGenerator` for data augmentation (flips, rotations, scaling).
  - Freezes base layers, leaving the top 30 layers open for fine-tuning.
  - Saves the trained model weights directly to `models/food_classifier.h5`.

To run CNN training:
```bash
python train_model.py
```

### YOLOv8 Object Detection
To support custom detection boxes, CalorieIQ generates custom scripts and configurations:
- **`train_yolo.py`**: A template script utilizing the `ultralytics` package.
- **`dataset/dataset.yaml`**: The configuration YAML mapping classes dynamically based on dataset subdirectories.

---

## 🔧 Troubleshooting & FAQ

> [!NOTE]
> **Issue**: `TensorFlow is NOT available. Classification will use color-heuristic fallback.`
> **Solution**: Run `pip install tensorflow==2.13.0` inside your active virtual environment.

> [!WARNING]
> **Issue**: Profile avatar is updated in the file system, but unchanged on the page.
> **Solution**: Clear browser cache or ensure the template references `profile_pic + '?t=' + timestamp`. CalorieIQ includes built-in cache busting to handle this.

> [!IMPORTANT]
> **Issue**: MySQL Connection Refused.
> **Solution**: Ensure your MySQL Server service is running. If not using MySQL, ignore this message; CalorieIQ automatically launches local SQLite (`calorie_tracker.db`) without crashing.

> [!TIP]
> **Issue**: MySQL cursor throws `InternalError: Unread result found` on sequential queries.
> **Solution**: Verify that your cursor initialization includes `buffered=True` in `database/connection.py`. CalorieIQ implements this by default to ensure results are fetched immediately and prevent synchronization issues.

---

*Need more details? Inspect individual code files in the directory or open an issue.*
