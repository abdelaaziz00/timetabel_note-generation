import os
import sys
import pymysql
import json

# Force UTF-8 encoding for valid output of emojis on Windows
sys.stdout.reconfigure(encoding='utf-8')

from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT

load_dotenv()

def get_db_connection():
    try:
        connection = pymysql.connect(
            host="localhost",
            user="root",
            password="",
            database="pythone_pro",
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except pymysql.MySQLError as err:
        print(f"❌ Database Connection Error: {err}")
        return None

def fetch_classes(cursor):
    cursor.execute("SELECT class_id, class_name FROM classes")
    return cursor.fetchall()

def fetch_subjects_for_class(cursor, class_id):
    # Join Subject -> Module -> Classes
    query = """
        SELECT s.subject_id, s.subject_name, s.admin_id2, t.name as teacher_name
        FROM subject s
        JOIN module m ON s.module_id = m.module_id
        JOIN teatcher t ON s.admin_id2 = t.admin_id2
        WHERE m.class_id = %s
    """
    cursor.execute(query, (class_id,))
    return cursor.fetchall()

def fetch_existing_schedule(cursor):
    # time_table schema: time_table_id, subject_id, jour, course_type, course_time, salle, groupe
    # We need teacher_id to check conflicts. Teacher is linked to Subject.
    query = """
        SELECT t.jour as day, t.course_time as start_time, s.admin_id2 as teacher_id
        FROM time_table t
        JOIN subject s ON t.subject_id = s.subject_id
    """
    cursor.execute(query)
    return cursor.fetchall()

import time

def generate_timetable_sql(api_key, context_data):
    client = genai.Client(api_key=api_key)
    
    # Create the prompt with context
    prompt = f"""
    CONTEXT DATA (JSON):
    {json.dumps(context_data, indent=2, default=str)}
    
    TASK:
    Generate a SQL script to populate the time_table for the specified class.
    Respect all constraints and existing busy slots.
    """
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash", # Try newer model for quota
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2
                ),
                contents=[prompt]
            )
            return response.text
        except Exception as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print(f"\n⚠️ Quota exceeded. Waiting 60 seconds before retry ({attempt + 1}/{max_retries})...")
                time.sleep(60)
            else:
                raise e
    
    raise Exception("Max retries exceeded for API.")

def start_wizard():
    print("\n--- 🧙 School Timetable Wizard ---")
    
    conn = get_db_connection()
    if not conn:
        return

    try:
        with conn.cursor() as cursor:
            # 1. Select Class
            classes = fetch_classes(cursor)
            if not classes:
                print("No classes found in database.")
                return

            print("\nAvailable Classes:")
            for idx, cls in enumerate(classes):
                print(f"{idx + 1}. {cls['class_name']}")
            
            choice = input("Select a Class (number): ")
            try:
                selected_class = classes[int(choice) - 1]
            except (ValueError, IndexError):
                print("Invalid selection.")
                return

            print(f"\n✅ Selected: {selected_class['class_name']}")

            # 2. Fetch Subjects & Get Hours
            subjects = fetch_subjects_for_class(cursor, selected_class['class_id'])
            if not subjects:
                print("No subjects found for this class.")
                return

            subject_requirements = []
            print("\n--- 📚 Subject Requirements ---")
            for subj in subjects:
                print(f"\nSubject: {subj['subject_name']} (Teacher: {subj['teacher_name']})")
                hours = input(f"Enter hours (e.g., '2h cour, 1.5h TD'): ")
                subject_requirements.append({
                    "subject_id": subj['subject_id'],
                    "subject_name": subj['subject_name'],
                    "teacher_id": subj['admin_id2'], # Using teacher linked to subject
                    "teacher_name": subj['teacher_name'],
                    "requested_hours": hours
                })

            # 3. Additional Constraints
            print("\n--- 📝 Constraints ---")
            user_constraints = input("Any specific constraints? (e.g., 'No class Friday afternoon'): ")

            # 4. Fetch Existing Conflicts
            existing_schedule = fetch_existing_schedule(cursor)

            # 5. Build Context
            context = {
                "target_class": selected_class,
                "subjects_requirements": subject_requirements,
                "existing_schedule": existing_schedule,
                "user_constraints": user_constraints
            }

            print("\n⏳ Generating Timetable with Gemini... Please wait.\n")
            
            # 6. Generate SQL
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                print("❌ API Key not found.")
                return

            generated_output = generate_timetable_sql(api_key, context)
            
            print("\n" + "="*40)
            print("🤖 GENERATED SCHEDULE PLAN")
            print("="*40)
            print(generated_output)
            print("="*40)

            # 7. Confirmation Loop
            confirm = input("\nDo you want to execute this SQL and save to the database? (y/n): ")
            if confirm.lower() == 'y':
                # Parse SQL from markdown block
                import re
                sql_match = re.search(r"```sql\n(.*?)```", generated_output, re.DOTALL)
                if sql_match:
                    sql_script = sql_match.group(1)
                    # Split constraints might be needed if multiple statements
                    # For simplicity, let's try executing as script if driver supports, or split by ;
                    statements = [s.strip() for s in sql_script.split(';') if s.strip()]
                    
                    try:
                        for stmt in statements:
                            cursor.execute(stmt)
                        conn.commit()
                        print("\n✅ Successfully saved to database!")
                    except Exception as sql_err:
                        print(f"\n❌ SQL Execution Error: {sql_err}")
                else:
                    print("❌ Could not extract SQL from response.")
            else:
                print("❌ Cancelled. No changes made.")

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    start_wizard()