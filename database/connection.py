import os
import sqlite3
import csv
import mysql.connector

DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_USER = os.environ.get("DB_USER", "root")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
DB_NAME = os.environ.get("DB_NAME", "calorie_tracker")
USE_SQLITE = False

def get_db_connection():
    global USE_SQLITE
    if USE_SQLITE:
        return sqlite3.connect("calorie_tracker.db")
    
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME
        )
        return conn
    except Exception as e:
        print(f"Warning: Failed to connect to MySQL database '{DB_NAME}' at {DB_HOST}: {e}")
        print("Attempting to connect to MySQL server without database to create it...")
        try:
            # Try to connect without specifying database to create it
            conn = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
            cursor.close()
            conn.close()
            
            # Reconnect with database name
            return mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
        except Exception as e2:
            print(f"Error: MySQL setup failed ({e2}). Falling back to SQLite.")
            USE_SQLITE = True
            return sqlite3.connect("calorie_tracker.db")

def init_db():
    conn = get_db_connection()
    is_sqlite = type(conn).__module__ == 'sqlite3'
    if is_sqlite:
        cursor = conn.cursor()
    else:
        cursor = conn.cursor(buffered=True)
    
    print(f"Initializing database. Database Engine: {'SQLite' if is_sqlite else 'MySQL'}")
    
    if is_sqlite:
        # Create SQLite Tables
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(100) UNIQUE NOT NULL,
            email VARCHAR(150) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL
        )""")
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS meal_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            food_name VARCHAR(100) NOT NULL,
            calories FLOAT NOT NULL,
            protein FLOAT NOT NULL,
            carbs FLOAT NOT NULL,
            fat FLOAT NOT NULL,
            fiber FLOAT NOT NULL DEFAULT 0.0,
            portion_size VARCHAR(50) NOT NULL,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )""")
        
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS nutrition (
            food_name VARCHAR(100) PRIMARY KEY,
            calories FLOAT NOT NULL,
            protein FLOAT NOT NULL,
            carbs FLOAT NOT NULL,
            fat FLOAT NOT NULL,
            fiber FLOAT NOT NULL
        )""")
    else:
        # Create MySQL Tables using schema.sql
        schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
        if os.path.exists(schema_path):
            with open(schema_path, "r") as f:
                schema_sql = f.read()
            
            # Split queries by semicolon and execute
            statements = schema_sql.split(";")
            for statement in statements:
                if statement.strip():
                    try:
                        cursor.execute(statement)
                    except Exception as ex:
                        print(f"Error running MySQL schema statement: {ex}")
        else:
            # Fallback inline creation for MySQL
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(100) UNIQUE NOT NULL,
                email VARCHAR(150) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL
            )""")
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS meal_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                food_name VARCHAR(100) NOT NULL,
                calories FLOAT NOT NULL,
                protein FLOAT NOT NULL,
                carbs FLOAT NOT NULL,
                fat FLOAT NOT NULL,
                fiber FLOAT NOT NULL DEFAULT 0.0,
                portion_size VARCHAR(50) NOT NULL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )""")
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS nutrition (
                food_name VARCHAR(100) PRIMARY KEY,
                calories FLOAT NOT NULL,
                protein FLOAT NOT NULL,
                carbs FLOAT NOT NULL,
                fat FLOAT NOT NULL,
                fiber FLOAT NOT NULL
            )""")
            
    # Dynamically alter table to add profile_pic if it doesn't exist
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN profile_pic VARCHAR(255) DEFAULT NULL")
    except Exception:
        pass

    conn.commit()
    cursor.close()
    conn.close()
    
    # Seed nutrition table from nutrition.csv
    seed_nutrition_table()

def seed_nutrition_table():
    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "nutrition.csv")
    if not os.path.exists(csv_path):
        print(f"Nutrition CSV not found at {csv_path}. Skipping seeding.")
        return
        
    try:
        # Check if table is empty
        rows = execute_query("SELECT COUNT(*) as count FROM nutrition", fetch=True, fetchone=True)
        count = rows['count'] if isinstance(rows, dict) else (rows[0] if rows else 0)
        
        if count > 0:
            print("Nutrition table already contains data. Skipping seeding.")
            return
            
        print("Seeding nutrition table from CSV...")
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                execute_query(
                    "INSERT INTO nutrition (food_name, calories, protein, carbs, fat, fiber) VALUES (%s, %s, %s, %s, %s, %s)",
                    (row['food_name'].lower(), float(row['calories']), float(row['protein']), float(row['carbs']), float(row['fat']), float(row['fiber']))
                )
        print("Successfully seeded nutrition table.")
    except Exception as e:
        print(f"Error seeding nutrition table: {e}")

def execute_query(query, params=(), fetch=False, fetchone=False, commit=True):
    conn = get_db_connection()
    is_sqlite = type(conn).__module__ == 'sqlite3'
    
    if is_sqlite:
        import sqlite3
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        # Translate placeholder syntax from MySQL (%s) to SQLite (?)
        query = query.replace('%s', '?')
    else:
        cursor = conn.cursor(dictionary=True, buffered=True)
        
    try:
        cursor.execute(query, params)
        if commit:
            conn.commit()
            
        if fetch:
            if fetchone:
                row = cursor.fetchone()
                if row and is_sqlite:
                    return dict(row)
                return row
            else:
                rows = cursor.fetchall()
                if is_sqlite:
                    return [dict(r) for r in rows]
                return rows
                
        return cursor.lastrowid
    except Exception as e:
        print(f"Database error executing query: {query}. Error: {e}")
        if commit:
            conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()
