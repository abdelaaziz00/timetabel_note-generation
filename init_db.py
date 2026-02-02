import mysql.connector
from mysql.connector import Error
import sys
import traceback

def log(msg):
    print(msg, flush=True)

def create_database():
    try:
        log("Starting database initialization...")
        # Connect to MySQL server (no database selected)
        try:
            log("Attempting to connect to MySQL (root@localhost)...")
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password=""
            )
            log("Connected to MySQL server.")
        except Error as e:
            log(f"Failed to connect to MySQL server: {e}")
            return

        cursor = conn.cursor()
        
        # Create database
        log("Creating database pythone_pro...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS pythone_pro")
        log("Database 'pythone_pro' created or already exists.")
        
        conn.close()
        
        # Connect to the new database
        try:
            log("Connecting to new database...")
            conn = mysql.connector.connect(
                host="localhost",
                user="root",
                password="",
                database="pythone_pro"
            )
        except Error as e:
             log(f"Failed to connect to database 'pythone_pro': {e}")
             return

        cursor = conn.cursor()
        
        # Create Tables
        tables = [
             """
            CREATE TABLE IF NOT EXISTS admin (
                admin_id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone_number VARCHAR(20),
                password VARCHAR(255) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS teatcher (
                admin_id2 INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                phone_number VARCHAR(20),
                password VARCHAR(255) NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS classes (
                class_id INT AUTO_INCREMENT PRIMARY KEY,
                class_name VARCHAR(255) NOT NULL,
                section VARCHAR(100),
                level VARCHAR(100)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS module (
                module_id INT AUTO_INCREMENT PRIMARY KEY,
                class_id INT,
                module_name VARCHAR(255),
                semester VARCHAR(50),
                FOREIGN KEY (class_id) REFERENCES classes(class_id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS subject (
                subject_id INT AUTO_INCREMENT PRIMARY KEY,
                module_id INT,
                admin_id2 INT,
                subject_name VARCHAR(255),
                FOREIGN KEY (module_id) REFERENCES module(module_id) ON DELETE CASCADE,
                FOREIGN KEY (admin_id2) REFERENCES teatcher(admin_id2) ON DELETE SET NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS student (
                student_id VARCHAR(50) PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                date_of_birth DATE,
                email VARCHAR(255) UNIQUE,
                phone_number VARCHAR(20),
                password VARCHAR(255)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS student_subject_information (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id VARCHAR(50),
                subject_id INT,
                controle FLOAT,
                Exam FLOAT,
                tp FLOAT,
                Moyenne FLOAT,
                FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subject(subject_id) ON DELETE CASCADE
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS time_table (
                time_table_id INT AUTO_INCREMENT PRIMARY KEY,
                subject_id INT,
                salle VARCHAR(50),
                jour VARCHAR(20),
                course_type VARCHAR(20),
                course_time TIME,
                groupe VARCHAR(50),
                FOREIGN KEY (subject_id) REFERENCES subject(subject_id) ON DELETE CASCADE
            )
            """,
             """
            CREATE TABLE IF NOT EXISTS supervision (
                supervision_id INT AUTO_INCREMENT PRIMARY KEY,
                admin_id INT,
                FOREIGN KEY (admin_id) REFERENCES admin(admin_id) ON DELETE CASCADE
            )
            """
        ]
        
        for table_sql in tables:
            try:
                cursor.execute(table_sql)
            except Error as e:
                log(f"Error creating table: {e}")
                
        # Insert initial data if empty
        cursor.execute("SELECT COUNT(*) FROM admin")
        if cursor.fetchone()[0] == 0:
            cursor.execute("INSERT INTO admin (name, email, phone_number, password) VALUES (%s, %s, %s, %s)", 
                           ("Admin", "admin@gmail.com", "1234567890", "admin123"))
            cursor.execute("INSERT INTO admin (name, email, phone_number, password) VALUES (%s, %s, %s, %s)", 
                           ("John Doe", "johndoe@example.com", "1234567890", "1111"))
            log("Initial admin added.")
            
        cursor.execute("SELECT COUNT(*) FROM teatcher")
        if cursor.fetchone()[0] == 0:
             cursor.execute("INSERT INTO teatcher (name, email, phone_number, password) VALUES (%s, %s, %s, %s)", 
                           ("Dr. Aziz", "dr.aziz@example.com", "0987654321", "aaaa"))
             log("Initial teacher added.")

        conn.commit()
        conn.close()
        log("Database initialization completed successfully.")

    except Error as e:
        log(f"Top level error: {e}")
        traceback.print_exc()
    except Exception as e:
        log(f"Unexpected error: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    create_database()
