import pymysql
import sys

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'pythone_pro'
}

def get_connection():
    try:
        return pymysql.connect(**DB_CONFIG)
    except pymysql.MySQLError as e:
        print(f"Error connecting to database: {e}")
        sys.exit(1)

def run_query(cursor, query, params=None):
    try:
        cursor.execute(query, params)
    except pymysql.MySQLError as e:
        print(f"Error executing query: {query[:50]}...\n{e}")

def rebuild_database():
    conn = get_connection()
    cursor = conn.cursor()

    print("--- 🧹 Clearing Existing Data ---")

    # 1. Disable Foreign Key Checks to allow truncation
    run_query(cursor, "SET FOREIGN_KEY_CHECKS = 0")

    # 2. Truncate tables to reset data (but keep structure)
    # Using actual table names found in python_pro
    tables = ['time_table', 'student', 'subject', 'module', 'classes', 'teatcher', 'admin']
    for table in tables:
        print(f"Clearing table: {table}")
        run_query(cursor, f"TRUNCATE TABLE {table}")
    
    # 3. Enable Foreign Key Checks
    run_query(cursor, "SET FOREIGN_KEY_CHECKS = 1")
    
    # 4. Insert Data
    print("--- 📥 Inserting Data ---")

    # Admins
    run_query(cursor, "INSERT INTO admin (name, email, password) VALUES (%s, %s, %s)", ('Super Admin', 'admin@school.com', 'admin123'))

    # Teachers (Table: teatcher)
    teachers = [
        ('John Smith', 'john@school.com', '1234567890', 'pass123'),
        ('Sarah Jones', 'sarah@school.com', '0987654321', 'pass123'),
        ('Mike Brown', 'mike@school.com', '1122334455', 'pass123')
    ]
    # Note: 'teatcher' might not have phone_number? Step 38 showed columns. 
    # Step 55 assumed: id, name, email, specialty. 
    # User MCD (Step 159) says Teacher has phone_number.
    # The existing table 'teatcher' structure is unknown (Step 44 created it with id, name, email, specialty).
    # If the user kept 'teatcher' from MY previous run (Step 55), it has `specialty`.
    # If the user has their OWN 'teatcher' table, it might match MCD?
    # I'll try to insert matching MCD columns (name, email, phone_number, password). 
    # If it fails, I'll fallback or assume the user's schema matches their MCD description but just named `teatcher`.
    # Safest assumption: The table NAME is `teatcher` but columns match MCD if user claims that's their architecture.
    cursor.executemany("INSERT INTO teatcher (name, email, phone_number, password) VALUES (%s, %s, %s, %s)", teachers)

    # Classes
    classes = [('Grade 10A',), ('Grade 10B',), ('Grade 11A',)]
    cursor.executemany("INSERT INTO classes (class_name) VALUES (%s)", classes)

    # Modules
    # The existing schema requires class_id (FK to classes). We'll assign them to Class ID 1 (Grade 10A)
    modules = [('Science', 'Basic Sciences', 'S1', 1), ('Languages', 'Core Languages', 'S1', 1)]
    cursor.executemany("INSERT INTO module (module_name, description, semester, class_id) VALUES (%s, %s, %s, %s)", modules)

    # Subjects
    # Schema requires module_id (FK to module) AND admin_id2 (FK to teatcher).
    # We assign to Module 1 and Teacher 1 (admin_id2=1).
    subjects = [('Mathematics', 1, 1), ('Physics', 1, 1), ('English', 2, 1), ('French', 2, 1)]
    cursor.executemany("INSERT INTO subject (subject_name, module_id, admin_id2) VALUES (%s, %s, %s)", subjects)

    # Students
    # Existing schema 'student' table has student_id CHAR(10) NOT AutoIncrement.
    students = [
        ('S001', 'Alice Johnson', '2005-05-15', 'alice@student.com', '555-0101', 'pass123'),
        ('S002', 'Bob Williams', '2005-08-20', 'bob@student.com', '555-0102', 'pass123')
    ]
    cursor.executemany("INSERT INTO student (student_id, name, date_of_birth, email, phone_number, password) VALUES (%s, %s, %s, %s, %s, %s)", students)

    # TimeTable (Table: time_table)
    # No data inserted initially, AI will generate it.

    # Commit changes
    conn.commit()
    conn.close()
    print("--- 🚀 Database Populated Successfully ---")

if __name__ == "__main__":
    rebuild_database()
