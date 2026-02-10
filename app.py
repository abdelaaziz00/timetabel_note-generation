from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import mysql.connector
import os
import json
import traceback
import re
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from Database.db import fetch_all_records, execute_query
import note_result
import table
from flask import send_from_directory, Flask, render_template, request, redirect, url_for, flash, jsonify
from prompts import SYSTEM_PROMPT

load_dotenv()


app = Flask(__name__)
app.secret_key = 'aziz'

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pythone_pro"
    )


#hadi dyal 3la wd login bach ta n3rfo l user 
def verify_user(email, password):
    # Create a database connection
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # ta nchofo wach prof 
    query_teatcher = "SELECT * FROM teatcher WHERE email = %s AND password = %s"
    cursor.execute(query_teatcher, (email, password))
    result_teatcher = cursor.fetchone()

    
    if result_teatcher:
        cursor.close()
        conn.close()
        return result_teatcher['admin_id2']  
    # ta nchofoh wach admine 
    query_admin = "SELECT * FROM admin WHERE email = %s AND password = %s"
    cursor.execute(query_admin, (email, password))
    result_admin = cursor.fetchone()

    
    if result_admin:
        cursor.close()
        conn.close()
        return 0  
    #ila l9ah ma hada ma hada ta returni- 1 
    cursor.close()
    conn.close()
    return -1

print (verify_user("dr.aziz@example.com", "aaaa"))
print ("///////////////////////////")
print (verify_user("johndoe@example.com", "1111"))
print (verify_user("johndoe@example.cffom", "1111"))



@app.route("/")
def home():
    return render_template('home.html')

#--------------------------------------------------------------------------- lcode dyal home 

@app.route("/home_student_note/<int:id>")
def home_note_students(id):
   
    db_connection = get_db_connection()
    cursor = db_connection.cursor(dictionary=True)

    #ila can admine ta nwriwh kolchi ga3 les classes
    if id == 0:
        
        cursor.execute("SELECT * FROM classes")
    else:
        #ilamakanch kan prof 
        cursor.execute("""
            SELECT DISTINCT class_id, class_name, section, level 
            FROM classes
            NATURAL JOIN module
            NATURAL JOIN subject
            WHERE subject.admin_id2 = %s
        """, (id,))

    
    classes = cursor.fetchall()

    cursor.close()
    db_connection.close()

    
    return render_template("pages/home_note_students.html", classes=classes, id=id)




@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        
        email = request.form.get("email")
        password = request.form.get("password")

       
        verifyuser = verify_user(email, password)
        
        if verifyuser != -1:
            return redirect(f"http://127.0.0.1:5000//home_student_note/{verifyuser}")
        else:
            #
            error = "Invalid email or password"
            return render_template("login.html", error=error)

    
    return render_template("login.html")


app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'output')


#hadi wahd fonction tatgeri lina  ga3 les pdf ta3 chi class o tatht zbl f student_report_1.pdf

import note_result
from flask import send_from_directory

@app.route('/generate_pdf', methods=['POST'])
def generate_pdf():
    class_name = request.form.get('class_name')
    semester = request.form.get('semester')
    
    # We will save the merged report to a specific filename
    # Sanitize inputs to prevent path issues if necessary, but for now assuming safe input
    filename = f"{class_name}_{semester}_report.pdf".replace(" ", "_")
    output_dir = os.path.join(os.getcwd(), 'output')
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    output_path = os.path.join(output_dir, filename)
    
    # Ensure note_result functions are accessible
    try:
        note_result.generate_and_merge_reports(
            class_name, 
            semester, 
            output_dir,
            output_path
        )
        return redirect(url_for('download_file', filename=filename))
    except Exception as e:
        print(f"Error generating PDF: {e}")
        flash(f"Error generating PDF: {e}", "error")
        # Redirect back to home or safe page if error
        # Assuming we can redirect to a referer or home
        return redirect("/")

@app.route('/download/<path:filename>')
def download_file(filename):
    output_dir = os.path.join(os.getcwd(), 'output')
    return send_from_directory(output_dir, filename, as_attachment=False)


    




 # hadi wahf fonction ta n3tiwha path otatranih 
# Removed obsolete run_python_script



#------------------------------------hna radi tbda crud 
#---------crud dyal timetabel bage

db_config = {
    'host': 'localhost',   
    'user': 'root',        
    'password': '',        
    'database': 'pythone_pro'  
}

id_class_hre = 1
@app.route('/emploi/<int:id_class_href>', methods=['GET', 'POST'])
def emploi(id_class_href):
    global id_class_hre

    id_class_hre=id_class_href
   
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    
    cursor.execute("""
        SELECT 
            s.subject_id, 
            s.subject_name 
        FROM 
            Classes c
        JOIN 
            Module m ON c.class_id = m.class_id
        JOIN 
            Subject s ON m.module_id = s.module_id
        WHERE 
            c.class_id = %s
    """, (id_class_href,))
    subjects = cursor.fetchall()  #

    query = """
    SELECT 
        tt.time_table_id,            -- Add the id field here
        c.class_name,
        m.semester,
        s.subject_name,
        t.name AS teacher_name,
        tt.jour AS day,
        tt.course_type,
        tt.course_time,
        tt.salle AS room,
        tt.groupe
    FROM 
        Classes c
      JOIN 
        Module m ON c.class_id = m.class_id
     JOIN 
        Subject s ON m.module_id = s.module_id
      JOIN 
        Teatcher t ON s.admin_id2 = t.admin_id2  -- Corrected
    JOIN 
        time_table tt ON s.subject_id = tt.subject_id
    WHERE 
        c.class_id = %s
    """
    cursor.execute(query, (id_class_href,))
    class_schedule = cursor.fetchall()  

    # Handle POST request for adding a new schedule entry
    if request.method == 'POST':
       
        subject_id = request.form['subject_id']
        salle = request.form['salle']
        jour = request.form['jour']
        course_type = request.form['course_type']
        course_time_start = request.form.get('course_time_start', None)

        
        time_map = {
            "8H30": "08:30:00",
            "10H30": "10:30:00",
            "14H30": "14:30:00",
            "16H30": "16:30:00",
        }
        course_time_start = time_map.get(course_time_start, course_time_start)

        
        group = None  
        if course_type == "TP":
            group = request.form['group']  

        try:
            
            cursor.execute("""
                INSERT INTO time_table (subject_id, salle, jour, course_type, course_time, groupe)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (subject_id, salle, jour, course_type, course_time_start, group))
            conn.commit()


            return redirect(f"/emploi/{id_class_hre}")

        except Exception as e:
            print(f"Error: {e}")

            return redirect(f"/emploi/{id_class_hre}")

        except Exception as e:
            print(f"Error: {e}")

    # Generate timetable PDF logic
    filename = None
    try:
        filename = f"emploi_du_temps_classe_{id_class_href}.pdf"
        output_dir = os.path.join(os.getcwd(), 'output')
        output_path = os.path.join(output_dir, filename)
        
        table.generate_pdf_schedule(id_class_href, output_path)
    except Exception as e:
        print(f"Error generating timetable PDF: {e}")
        filename = None
    
    cursor.close()
    conn.close()

    
    
    return render_template(
        "pages/emploi/emploi.html",
        class_schedule=class_schedule,
        subjects=subjects,
        filename=filename,
        id_class=id_class_href # Pass for AI button link
    )

# --- AI AUTOMATION ROUTES ---

@app.route('/ai_setup/<int:class_id>', methods=['GET'])
def ai_setup(class_id):
    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            # Fetch class name
            cursor.execute("SELECT class_name FROM classes WHERE class_id = %s", (class_id,))
            class_info = cursor.fetchone()
            if not class_info:
                flash("Class not found", "error")
                return redirect(url_for('home'))

            # Fetch subjects for this class
            query = """
                SELECT s.subject_id, s.subject_name, t.name as teacher_name
                FROM subject s
                JOIN module m ON s.module_id = m.module_id
                JOIN teatcher t ON s.admin_id2 = t.admin_id2
                WHERE m.class_id = %s
            """
            cursor.execute(query, (class_id,))
            subjects = cursor.fetchall()
            
            return render_template('pages/emploi/ai_setup.html', 
                                   class_id=class_id, 
                                   class_name=class_info['class_name'], 
                                   subjects=subjects)
    except Exception as e:
        print(f"Error in AI setup: {e}")
        return redirect(url_for('emploi', id_class_href=class_id))
    finally:
        conn.close()

def fetch_existing_schedule(cursor):
    # Fetch all existing busy slots
    query = """
        SELECT t.jour as day, t.course_time as start_time, s.admin_id2 as teacher_id
        FROM time_table t
        JOIN subject s ON t.subject_id = s.subject_id
    """
    cursor.execute(query)
    return cursor.fetchall()

def generate_timetable_with_gemini(api_key, context_data):
    client = genai.Client(api_key=api_key)
    prompt = f"""
    CONTEXT DATA (JSON):
    {json.dumps(context_data, indent=2, default=str)}
    
    TASK:
    Generate a SQL script to populate the time_table for the specified class.
    Respect all constraints and existing busy slots.
    """
    
    max_retries = 5
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",  
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.2
                ),
                contents=[prompt]
            )
            return response.text
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                if attempt < max_retries - 1:
                    # Exponential backoff: 60s, 90s, 135s...
                    wait_time = 60 * (1.5 ** attempt) 
                    
                    # Try to parse explicit retry delay from error message just in case
                    match = re.search(r"retry in (\d+(\.\d+)?)s", error_str)
                    if match:
                        suggested_wait = float(match.group(1)) + 5
                        if suggested_wait > wait_time:
                            wait_time = suggested_wait
                    
                    print(f"[WARN] Quota exceeded. Waiting {wait_time:.1f}s before retry ({attempt + 1}/{max_retries})...")
                    time.sleep(wait_time)
                else:
                    raise Exception("Quota exceeded even after multiple retries. Please try again later.")
            else:
                raise e


@app.route('/ai_generate', methods=['POST'])
def ai_generate_timetable():
    class_id = request.form.get('class_id')
    constraints = request.form.get('constraints')
    
    # Collect requested hours from form
    requested_hours_map = {}
    for key in request.form:
        if key.startswith("hours_"):
            subject_id = key.split("_")[1]
            requested_hours_map[subject_id] = request.form[key]

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        flash("Gemini API Key not found in .env", "error")
        return redirect(url_for('ai_setup', class_id=class_id))

    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            # 1. Fetch Class Info
            cursor.execute("SELECT class_id, class_name FROM classes WHERE class_id = %s", (class_id,))
            selected_class = cursor.fetchone()

            # 2. Fetch Subjects & Teachers
            query_subj = """
                SELECT s.subject_id, s.subject_name, s.admin_id2, t.name as teacher_name
                FROM subject s
                JOIN module m ON s.module_id = m.module_id
                JOIN teatcher t ON s.admin_id2 = t.admin_id2
                WHERE m.class_id = %s
            """
            cursor.execute(query_subj, (class_id,))
            subjects = cursor.fetchall()
            
            # 3. Build Subject Requirements List
            subject_requirements = []
            for subj in subjects:
                req_hours = requested_hours_map.get(str(subj['subject_id']), "2h Cours")
                subject_requirements.append({
                    "subject_id": subj['subject_id'],
                    "subject_name": subj['subject_name'],
                    "teacher_id": subj['admin_id2'],
                    "teacher_name": subj['teacher_name'],
                    "requested_hours": req_hours
                })

            # 4. Existing Schedule
            existing_schedule = fetch_existing_schedule(cursor)

            # 5. Build Context
            context = {
                "target_class": selected_class,
                "subjects_requirements": subject_requirements,
                "existing_schedule": existing_schedule,
                "user_constraints": constraints
            }

            # 6. Call AI
            print(f"Calling Gemini with Constraints: {constraints}")
            generated_output = generate_timetable_with_gemini(api_key, context)
            print("Gemini Response Recieved:")
            print(generated_output)
            print("--------------------------------------------------")

            # 7. Parse & Execute SQL
            # Try to find SQL block with or without "sql" tag, or just take the whole text if it looks like SQL
            sql_match = re.search(r"```(?:sql)?\s*(.*?)```", generated_output, re.DOTALL | re.IGNORECASE)
            
            sql_script = ""
            if sql_match:
                sql_script = sql_match.group(1)
            else:
                # If no code blocks, check if the output itself starts with INSERT
                if "INSERT INTO" in generated_output:
                    sql_script = generated_output
            
            if sql_script:
                print(f"Extracted SQL Script: {sql_script[:100]}...") # Print first 100 chars
                statements = [s.strip() for s in sql_script.split(';') if s.strip()]
                
                # Execute each statement
                count = 0
                for stmt in statements:
                    # simplistic check to avoid executing non-SQL lines if parsing failed
                    if stmt.lower().startswith("insert") or stmt.lower().startswith("update") or stmt.lower().startswith("delete"):
                        cursor.execute(stmt)
                        count += 1
                
                conn.commit()
                if count > 0:
                    flash(f"Success! {count} slots added by AI.", "success")
                else:
                    flash("AI returned text but no valid INSERT statements were found.", "warning")
            else:
                flash("AI failed to return valid SQL (No code block found). Check terminal for raw output.", "error")
                print("Failed output:", generated_output)

    except Exception as e:
        print(f"Error generating timetable: {e}")
        traceback.print_exc()
        flash(f"Error: {e}", "error")
    finally:
        conn.close()

    return redirect(url_for('emploi', id_class_href=class_id))

    
@app.route('/delete_record/<int:record_id>', methods=['GET'])
def delete_record(record_id):

    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM time_table WHERE time_table_id = %s", (record_id,))  # Or use id if that's the correct column
        conn.commit()  # Commit the transaction
        return redirect(f"/emploi/{id_class_hre}")  


    except Exception as e:
        print(f"Error deleting record: {e}")
        conn.rollback()  
        return redirect(f"/emploi/{id_class_hre}")  

    finally:
        cursor.close()
        conn.close()

@app.route('/edit_record/<int:record_id>', methods=['GET', 'POST'])
def edit_record(record_id):
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    
    cursor.execute("SELECT * FROM subject")
    subjects = cursor.fetchall()  

   
    cursor.execute("SELECT * FROM time_table WHERE time_table_id = %s", (record_id,))
    record = cursor.fetchone()

    if record is None:
        return redirect(f"/emploi/{id_class_hre}")  

    
    if request.method == 'POST':
        subject_id = request.form['subject_id']
        salle = request.form['salle']
        jour = request.form['jour']
        course_type = request.form['course_type']
        course_time_start = request.form.get('course_time_start', None)

        
        time_map = {
            "8H30": "08:30:00",
            "10H30": "10:30:00",
            "14H30": "14:30:00",
            "16H30": "16:30:00",
        }

        course_time_start = time_map.get(course_time_start, course_time_start)

        
        group = None  
        if course_type == "TP":
            group = request.form['group']  

        try:
           
            cursor.execute("""
                UPDATE time_table 
                SET subject_id = %s, salle = %s, jour = %s, course_type = %s, course_time = %s, groupe = %s
                WHERE time_table_id = %s
            """, (subject_id, salle, jour, course_type, course_time_start, group, record_id))
            conn.commit() 

            return redirect(f"/emploi/{id_class_hre}") 

        except Exception as e:
            print(f"Error updating record: {e}")
            conn.rollback()  
            return redirect(f"/emploi/{id_class_hre}")  

    
    cursor.close()
    conn.close()

    
    return render_template("pages/emploi/edit_record.html", record=record, subjects=subjects)

#salina had crud 


# Removed old generate_timetable hack function







#hadi crud jdida dyal admine 
@app.route('/admin')
def admin_list():
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT * FROM admin")
            admins = cursor.fetchall()
    finally:
        connection.close()
    return render_template("pages/admin/admin.html", admins=admins)

@app.route('/admin/add', methods=['GET', 'POST'])
def add_admin():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone_number = request.form['phone_number']
        password = request.form['password']
        
        connection = get_db_connection()
        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO admin (name, email, phone_number, password)
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (name, email, phone_number, password))
                connection.commit()
            flash('Administrateur ajouté avec succès!', 'success')
        finally:
            connection.close()
        return redirect(url_for('admin_list'))
    return render_template('pages/admin/admin_form.html', action="Ajouter")

@app.route('/admin/edit/<int:admin_id>', methods=['GET', 'POST'])
def edit_admin(admin_id):
    """
    Permet de modifier les informations d'un administrateur.
    """
    connection = get_db_connection()
    try:
        if request.method == 'POST':
            
            name = request.form['name']
            email = request.form['email']
            phone_number = request.form['phone_number']
            password = request.form['password']
            
            
            with connection.cursor() as cursor:
                sql = """
                UPDATE admin
                SET name = %s, email = %s, phone_number = %s, password = %s
                WHERE admin_id = %s
                """
                cursor.execute(sql, (name, email, phone_number, password, admin_id))
                connection.commit()
            flash('Administrateur modifié avec succès!', 'success')
            
            return redirect(url_for('admin_list'))
        else:
            
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM admin WHERE admin_id = %s", (admin_id,))
                admin = cursor.fetchone()
    finally:
        connection.close()
    
    
    return render_template('pages/admin/admin_form.html', admin=admin, action="Modifier")

#st3mlnah ha 3la wd url 
app.secret_key = os.urandom(24)  

@app.route('/admin/delete/<int:admin_id>', methods=['POST'])
def delete_admin(admin_id):
    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM supervision WHERE admin_id = %s", (admin_id,))
            
            
            cursor.execute("DELETE FROM admin WHERE admin_id = %s", (admin_id,))
            
            connection.commit()
        
        
        flash('Administrateur supprimé avec succès!', 'success')
    finally:
        connection.close()
    
    
    return redirect(url_for('admin_list'))

    

#crud dyal teacher


@app.route('/add_teacher', methods=['GET', 'POST'])
def add_teacher():
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

   
    query = """
        SELECT 
            t.admin_id2 AS teacher_id,
            t.name AS teacher_name,
            t.email AS teacher_email,
            t.phone_number AS teacher_phone
        FROM 
            Teatcher t
    """
    cursor.execute(query)
    teachers_data = cursor.fetchall()

    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone_number = request.form['phone_number']
        password = request.form['password']

        import hashlib
        hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

        try:
            
            insert_query = """
                INSERT INTO Teatcher (name, email, phone_number, password)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(insert_query, (name, email, phone_number, hashed_password))
            conn.commit()
            print("Teacher added successfully!")

            
            return redirect(url_for('add_teacher'))
        except mysql.connector.Error as e:
            print(f"Error inserting teacher: {e}")
            return "An error occurred while adding the teacher."
        finally:
            cursor.close()
            conn.close()

    
    cursor.close()
    conn.close()

    
    return render_template('pages/emploi/teacher.html', teachers=teachers_data)

@app.route('/delete_teacher/<int:teacher_id>', methods=['GET'])
def delete_teacher(teacher_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM Teatcher WHERE admin_id2 = %s", (teacher_id,))
        conn.commit()  
        return redirect(url_for('add_teacher'))

    except Exception as e:
        print(f"Error deleting teacher: {e}")
        conn.rollback()  
        return redirect(url_for('add_teacher'))  

    finally:
        cursor.close()
        conn.close()

@app.route('/edit_teacher/<int:teacher_id>', methods=['GET', 'POST'])
def edit_teacher(teacher_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone_number = request.form['phone_number']
        password = request.form['password']

        hashed_password = None
        if password:
            import hashlib
            hashed_password = hashlib.sha256(password.encode('utf-8')).hexdigest()

        try:
            if hashed_password:
                update_query = """
                    UPDATE Teatcher 
                    SET name = %s, email = %s, phone_number = %s, password = %s 
                    WHERE admin_id2 = %s
                """
                cursor.execute(update_query, (name, email, phone_number, hashed_password, teacher_id))
            else:
                update_query = """
                    UPDATE Teatcher 
                    SET name = %s, email = %s, phone_number = %s
                    WHERE admin_id2 = %s
                """
                cursor.execute(update_query, (name, email, phone_number, teacher_id))

            conn.commit()
            return redirect(url_for('add_teacher'))  
        except Exception as e:
            print(f"Error updating teacher: {e}")
            conn.rollback()
        finally:
            cursor.close()
            conn.close()

    try:
        query = "SELECT admin_id2 AS teacher_id, name, email, phone_number FROM Teatcher WHERE admin_id2 = %s"
        cursor.execute(query, (teacher_id,))
        teacher = cursor.fetchone()
    except Exception as e:
        print(f"Error fetching teacher: {e}")
        teacher = None
    finally:
        cursor.close()
        conn.close()

    return render_template('pages/emploi/edit_teacher.html', teacher=teacher)


db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'pythone_pro'
}


#tflsif tzbel dyal sahb youness ta igib mn db.py 
def execute_query1(query, params=None, fetch=True):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(query, params)
        if fetch:
            result = cursor.fetchall()
        else:
            conn.commit()
            result = None
        return result
    except mysql.connector.Error as e:
        return f"Error: {e}"
    finally:
        cursor.close()
        conn.close()


# ****************** View All Students ******************
@app.route("/student/<int:id_class>")
def students(id_class):
    print(f"Class ID: {id_class}")  # Print the class ID
    global id_st_class
    id_st_class = id_class

    query = """
        SELECT DISTINCT st.student_id, st.name, st.date_of_birth, st.email, st.phone_number
        FROM 
            classes c
        JOIN 
            module m ON m.class_id = c.class_id
        JOIN 
            subject s ON s.module_id = m.module_id
        JOIN 
            student_subject_information ss ON ss.subject_id = s.subject_id
        JOIN 
            student st ON ss.student_id = st.student_id
        WHERE 
            c.class_id = %s;
    """


    data = execute_query1(query, (id_st_class,))


    if isinstance(data, str) and data.startswith("Error"):
        return jsonify({"status": "error", "message": data}), 500

    return render_template("pages/Students/students.html", data=data)


# ****************** Create Student ******************
@app.route("/student/new", methods=["GET"])
def create_student_form():
    return render_template("pages/Students/create.html")


@app.route("/student/new", methods=["POST"])
def create_student():
    student_id = request.form.get("student_id")
    name = request.form.get("name")
    date_of_birth = request.form.get("date_of_birth")
    email = request.form.get("email")
    phone_number = request.form.get("phone_number")
    password = request.form.get("password")

    if not all([student_id, name, date_of_birth, email, phone_number, password]):
        return render_template("pages/Students/create.html", error="All fields are required")

    # Validate student_id format (e.g., starts with 'E' followed by digits)
    if not student_id.startswith('E') or not student_id[1:].isdigit():
        return render_template("pages/Students/create.html", error="Student ID must start with 'E' followed by digits")

    query = """
        INSERT INTO student (student_id, name, date_of_birth, email, phone_number, password)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (student_id, name, date_of_birth, email, phone_number, password)
    result = execute_query1(query, params, fetch=False)

    if isinstance(result, str) and result.startswith("Error"):
        return render_template("pages/Students/create.html", error=result)

    return redirect(f"/student/{id_st_class}")


# ****************** Edit Student ******************
@app.route('/edit_student/<string:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):
    query = "SELECT * FROM student WHERE student_id = %s"
    student = execute_query1(query, (student_id,), fetch=True)

    if not student:
        return redirect(f"/student/{id_st_class}")

    if request.method == 'POST':
        name = request.form['name']
        date_of_birth = request.form['date_of_birth']
        email = request.form['email']
        phone_number = request.form['phone_number']
        password = request.form['password']

        if password:
            query = """
                UPDATE student 
                SET name = %s, date_of_birth = %s, email = %s, phone_number = %s, password = %s 
                WHERE student_id = %s
            """
            params = (name, date_of_birth, email, phone_number, password, student_id)
        else:
            query = """
                UPDATE student 
                SET name = %s, date_of_birth = %s, email = %s, phone_number = %s 
                WHERE student_id = %s
            """
            params = (name, date_of_birth, email, phone_number, student_id)

        result = execute_query1(query, params, fetch=False)

        if isinstance(result, str) and result.startswith("Error"):
            return render_template("pages/Students/edit.html", student=student[0], error=result)

        return redirect(f"/student/{id_st_class}")

    return render_template("pages/Students/edit.html", student=student[0])


# ****************** Delete Student ******************
@app.route('/delete_student/<string:student_id>', methods=['GET'])
def delete_student(student_id):
    query = "DELETE FROM student WHERE student_id = %s"
    result = execute_query1(query, (student_id,), fetch=False)

    if isinstance(result, str) and result.startswith("Error"):
        return jsonify({"status": "error", "message": result}), 500

    return redirect(f"/student/{id_st_class}")


#hadi bhal li fat mes 3la wd etudion semester 1
@app.route('/generate-bulletin', methods=['POST'])
def generate_bulletin():
    
    student_id = request.form.get('student_id')
    semester = request.form.get('semester')
    
    
    def get_semester(b: int) -> str:
        return f"Semester {b}"

    # Generate bulletin logic
    try:
        # Construct dynamic filename
        filename = f"bulletin_{student_id}_semester_{semester}.pdf"
        output_dir = os.path.join(os.getcwd(), 'output')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        output_path = os.path.join(output_dir, filename)

        # Call the generation function directly
        # Ensure semester is formatted correctly as expected by the function (e.g. "Semester 1")
        formatted_semester = get_semester(int(semester))
        note_result.generate_student_report(student_id, formatted_semester, output_path)

        # Redirect to download
        return redirect(url_for('download_file', filename=filename))

    except Exception as e:
        print(f"Error generating bulletin: {e}")
        flash(f"Error generating bulletin: {e}", "error")
        # Fail safe redirect
        return redirect(f"/student/1")


    #********************* crud module

@app.route("/module/<int:id_class>")
def modules(id_class):
    print(id_class)
    global idmodc
    idmodc = id_class
    query = """
        SELECT 
            m.module_id, 
            c.class_name, 
            m.module_name, 
            m.description, 
            m.semester 
        FROM 
            module m
        INNER JOIN 
            Classes c 
        ON 
            m.class_id = c.class_id
        WHERE c.class_id = %s
    """
    
    data = fetch_all_records("module", query, (id_class,))

    if "error" in data:
        return jsonify({"status": "error", "message": data["error"]}), 500

    return render_template("pages/Module/module.html", modules=data)

@app.route("/module/new", methods=["POST"])
def create_module_post():
    module_name = request.form.get("module_name")
    description = request.form.get("description")
    semester = request.form.get("semester")
    class_id = request.form.get("class_id")

    if not all([module_name, description, semester, class_id]):
        query = "SELECT class_id, class_name FROM Classes;"
        classes = fetch_all_records("Classes", query)
        return render_template("pages/module/create.html", error="All fields are required", classes=classes)

    
    query = """
        INSERT INTO module (module_name, description, semester, class_id)
        VALUES (%s, %s, %s, %s)
    """
    params = (module_name, description, semester, class_id)

    
    result = execute_query(query, params, fetch=False)

    
    if isinstance(result, str) and result.startswith("Error"):
        query = "SELECT class_id, class_name FROM Classes;"
        classes = fetch_all_records("Classes", query)
        return render_template("pages/Module/create.html", error=result, classes=classes)

    
    return redirect(f"/module/{idmodc}")

@app.route("/module/new", methods=["GET"])
def create_module():
    query = "SELECT class_id, class_name FROM Classes;"
    classes = fetch_all_records("Classes", query)

    if "error" in classes:
        return jsonify({"status": "error", "message": classes["error"]}), 500

    return render_template("pages/Module/create.html", classes=classes)

@app.route('/delete_module/<int:module_id>', methods=['GET'])
def delete_module(module_id):
    
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM module WHERE module_id = %s", (module_id,))  # Ensure parameter is a tuple
        conn.commit()  

        
        return redirect(f"/module/{idmodc}")

    except Exception as e:
        print(f"Error deleting module_id: {e}")
        conn.rollback()  
        return redirect("/module")

    finally:
        cursor.close()
        conn.close()

@app.route('/edit_module/<int:module_id>', methods=['GET', 'POST'])
def edit_module(module_id):

    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)  # Use dictionary=True to fetch data as key-value pairs

    try:
        if request.method == 'GET':
            # Fetch the module data and available classes
            cursor.execute("SELECT * FROM module WHERE module_id = %s", (module_id,))
            module = cursor.fetchone()

            cursor.execute("SELECT class_id, class_name FROM classes")
            classes = cursor.fetchall()

            if not module:
                return redirect(f"/module/{idmodc}")  # Redirect to modules page if module not found

            return render_template(
                "pages/Module/edit.html",
                module=module,
                classes=classes
            )

        elif request.method == 'POST':
           
            module_name = request.form.get('module_name')
            description = request.form.get('description')
            semester = request.form.get('semester')
            class_id = request.form.get('class_id')

            
            cursor.execute("""
                UPDATE module
                SET module_name = %s, description = %s, semester = %s, class_id = %s
                WHERE module_id = %s
            """, (module_name, description, semester, class_id, module_id))
            conn.commit()

            return redirect(f"/module/{idmodc}")  
    except Exception as e:
        print(f"Error editing module_id {module_id}: {e}")
        conn.rollback()
        return redirect(f"/module/{idmodc}")  

    finally:
        cursor.close()
        conn.close()


#------------------crud dyal notes
@app.route("/notes/<int:id_sub>")
def notes(id_sub):
    global gl
    gl = id_sub
    print (gl)
    query = """
        SELECT 
            ssi.student_id,
            st.name AS name,
            sub.module_id,
            m.module_name,
            ssi.subject_id,
            sub.subject_name,
            ssi.Exam,
            ssi.Controle,
            ssi.Tp,
            ssi.Moyenne,
            ssi.Presance
        FROM 
            student_subject_information ssi
        JOIN 
            Student st ON ssi.student_id = st.student_id
        JOIN 
            Subject sub ON ssi.subject_id = sub.subject_id
        JOIN 
            module m ON sub.module_id = m.module_id
        WHERE 
            sub.subject_id = %s;  -- Filter by the provided subject ID
    """
    data = fetch_all_records("student_subject_information", query, [id_sub])

    if "error" in data:
        return jsonify({"status": "error", "message": data["error"]}), 500

    return render_template("pages/Note/notes.html", data=data, id_sub=id_sub)


#   *************************EDITNOTE****************************
@app.route('/edit_student_subject/<int:student_id>/<int:subject_id>', methods=['GET', 'POST'])
def edit_student_subject(student_id, subject_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)

    
    cursor.execute("""
        SELECT * FROM student_subject_information
        WHERE student_id = %s AND subject_id = %s
    """, (student_id, subject_id))
    student_subject_information = cursor.fetchone()

    if not student_subject_information:
        
        return redirect(f"/notes/{subject_id}")

    if request.method == 'POST':
        try:
            controle = float(request.form.get('Controle', 0))
            exam = float(request.form.get('Exam', 0))
            tp = float(request.form.get('Tp', 0))
            controle_percentage = float(request.form.get('controle_percentage', 0))
            final_exam_percentage = float(request.form.get('final_exam_percentage', 0))
            tp_percentage = float(request.form.get('tp_percentage', 0))
            presance = request.form.get('Presance', 'Absent')

            
            moyenne = (
                (controle * controle_percentage / 100) +
                (exam * final_exam_percentage / 100) +
                (tp * tp_percentage / 100)
            )

            
            cursor.execute("""
                UPDATE student_subject_information
                SET Controle = %s, Exam = %s, Tp = %s,
                    Moyenne = %s, Presance = %s
                WHERE student_id = %s AND subject_id = %s
            """, (controle, exam, tp, moyenne, presance, student_id, subject_id))
            conn.commit()

            
            return redirect(f"/notes/{subject_id}")

        except Exception as e:
            
            print(f"Error updating record: {e}")
            conn.rollback()
            return jsonify({"status": "error", "message": str(e)}), 500

        finally:
            cursor.close()
            conn.close()

    
    return render_template("pages/Note/edit.html", student_subject_information=student_subject_information)


# ************************************************delete_note******
@app.route('/delete_student_subject/<int:student_id>/<int:subject_id>', methods=['GET'])
def delete_student_subject(student_id, subject_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM student_subject_information WHERE subject_id = %s AND student_id = %s", (subject_id, student_id))
        conn.commit()  
        return redirect(f"/notes/{subject_id}")

    except Exception as e:
        print(f"Error deleting student_subject_information for student_id: {student_id}, subject_id: {subject_id} - {e}")
        conn.rollback()  
        return redirect(f"/notes/{subject_id}")

    finally:
        cursor.close()
        conn.close()









# crud subject 
@app.route("/subjects/<int:id_mod>")
def subjects(id_mod):
    global id__mod
    id__mod = id_mod
    query = """
        SELECT 
            s.subject_id, 
            s.subject_name, 
            t.name AS teacher_name, 
            m.module_name
        FROM 
            Subject s
        INNER JOIN 
            Teatcher t ON s.admin_id2 = t.admin_id2
        INNER JOIN 
            Module m ON s.module_id = m.module_id
        WHERE
            m.module_id = %s;
        
    """
    data = fetch_all_records("Subject", query, (id_mod,))

    if "error" in data:
        return jsonify({"status": "error", "message": data["error"]}), 500

    return render_template("pages/Subject/subjects.html", subjects=data)

# Create a new subject
@app.route("/subjects/new", methods=["GET", "POST"])
def create_subject():
    if request.method == "GET":
        modules = fetch_all_records("Module", "SELECT module_id, module_name FROM Module;")
        teachers = fetch_all_records("Teatcher", "SELECT admin_id2, name FROM Teatcher;")
        
        if "error" in modules or "error" in teachers:
            return jsonify({"status": "error", "message": modules.get("error", "") or teachers.get("error", "")}), 500

        return render_template("pages/Subject/create.html", modules=modules, teachers=teachers)

    elif request.method == "POST":
        subject_name = request.form.get("subject_name")
        module_id = request.form.get("module_id")
        admin_id2 = request.form.get("admin_id2")
        
        if not all([subject_name, module_id, admin_id2]):
            return redirect("/subjects/new")  

        query = """
            INSERT INTO Subject (subject_name, module_id, admin_id2)
            VALUES (%s, %s, %s);
        """
        params = (subject_name, module_id, admin_id2)
        execute_query(query, params, fetch=False)

        return redirect(f"/subjects/{subject_id}")



# *************************** Edit Subject ********************************
@app.route('/edit_subject/<int:subject_id>', methods=['GET', 'POST'])
def edit_subject(subject_id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)  

    try:
        if request.method == 'GET':
            cursor.execute("SELECT * FROM Subject WHERE subject_id = %s", (subject_id,))
            subject = cursor.fetchone()

            cursor.execute("SELECT module_id, module_name FROM Module")
            modules = cursor.fetchall()

            cursor.execute("SELECT admin_id2, name FROM Teatcher")
            teachers = cursor.fetchall()

            if not subject:
                return redirect(f"/subjects/{subject_id}")  

            return render_template(
                "pages/Subject/edit.html",
                subject=subject,
                modules=modules,
                teachers=teachers
            )

        elif request.method == 'POST':
            subject_name = request.form.get('subject_name')
            module_id = request.form.get('module_id')
            admin_id2 = request.form.get('admin_id2')
            

            
            cursor.execute("""
                UPDATE Subject
                SET subject_name = %s, module_id = %s, admin_id2 = %s
                WHERE subject_id = %s
            """, (subject_name, module_id, admin_id2, subject_id))
            conn.commit()

            return redirect(f"/subjects/{subject_id}")  

    except Exception as e:
        print(f"Error editing subject_id {subject_id}: {e}")
        conn.rollback()
        return redirect(f"/subjects/{subject_id}")  

    finally:
        cursor.close()
        conn.close()



@app.route('/delete_subject/<int:subject_id>', methods=['GET'])
def delete_subject(subject_id):
    # Establish MySQL connection
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    try:
        cursor.execute("DELETE FROM subject WHERE subject_id = %s", (subject_id,))
        conn.commit()  
        return redirect(f"/subjects/{subject_id}")

    except Exception as e:
        print(f"Error deleting subject_id: {e}")
        conn.rollback()  
        return redirect(f"/subjects/{subject_id}")

    finally:
        cursor.close()
        conn.close()

        

if __name__ == "__main__":
    app.run(debug=True)



