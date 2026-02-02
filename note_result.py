from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Spacer, Image
import mysql.connector
import os
import glob
from PyPDF2 import PdfMerger
from PyPDF2 import PdfWriter, PdfReader

#*hanoma hna  lparti ta3 had zbel ta n3tiwh student o semester ota dir creation dya;lo bno9at *****************
def generate_student_report(student_id, semester, output_file):
    """
    Generates a PDF report of a student's notes based on their student ID and semester.

    Args:
        student_id (str): The student's ID.
        semester (str): The semester to filter data by.
        output_file (str): Path where the PDF will be saved.
    """
    student_notes = []



    #*lpartiya lfoganiya ta3 lcode  *****************
    def create_header():
        image_left = os.path.join(os.getcwd(), 'images', 'ibenzouherlogo.webp')
        image_right = os.path.join(os.getcwd(), 'images', 'log.png')
        
        header_data = [
            [Image(image_left, width=100, height=100), "", Image(image_right, width=250, height=100)],
        ]
        
        header_table = Table(header_data, colWidths=[100, 200, 250])
        header_style = TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        header_table.setStyle(header_style)    
        return header_table
    



    #*student information *****************
    def student_information(student_name, student_id):
        header_data = [
            ["Student Name:", student_name],
            ["Student ID:", student_id],
            ["semester:", semester],
        ]
        
        header_table = Table(header_data, colWidths=[100, 200, 200])
        header_style = TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),           # Align all text to the left
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),        # Vertically align to the middle
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'), # Bold font for the first column
            ('FONTSIZE', (0, 0), (-1, -1), 12),           # Set font size
            ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue), # Background color for the first row
            ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke), # Background for other rows
            ('TEXTCOLOR', (0, 0), (0, -1), colors.darkblue), # Text color for labels
            ('BOX', (0, 0), (-1, -1), 1.5, colors.black),  # Outer border
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),  # Gridlines
        ])
        header_table.setStyle(header_style)      
        return header_table
    



    #*no9at ta3 module 1   *****************
    def create_module_table(module_name, module_note, element_data):
        module_header = [[module_name, "Note: " + module_note]]
        student_notes.append(module_note)
        module_header_table = Table(module_header, colWidths=[180, 340])
        module_header_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.lightblue),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ])
        module_header_table.setStyle(module_header_style)
        inner_colWidths = [120, 80, 80, 80, 80, 80]
        inner_ts = TableStyle([
            ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('BOX', (0, 0), (-1, -1), 1, colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.lightgrey]),
        ])
        element_table = Table(element_data, colWidths=inner_colWidths)
        element_table.setStyle(inner_ts)

        module_table = Table([[module_header_table], [element_table]])
        module_table_style = TableStyle([
            ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ])
        module_table.setStyle(module_table_style)
        
        return module_table
    


    #*njibo daba mn database  *****************
    # Database Connection
    db_connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="pythone_pro"
    )
    cursor = db_connection.cursor()

    query = """
    SELECT 
        m.module_name, s.subject_name, ss.controle, ss.Exam, ss.tp, st.name , ss.Moyenne 
    FROM 
        module m
    JOIN subject s ON s.module_id = m.module_id
    JOIN student_subject_information ss ON ss.subject_id = s.subject_id
    JOIN student st ON ss.student_id = st.student_id
    WHERE 
        st.student_id = %s AND m.semester = %s;
    """
    
    cursor.execute(query, (student_id, semester))
    results = cursor.fetchall()




    #***************** hadchi li jbna mn dagta base kanf9oh 3la les module  *****************
    # Process Data
    module_data = []
    student_name = None
    for row in results:
        module_name, subject_name, controle, Exam, tp, student_name, Moyenne = row
        note_finale = Moyenne
        print (note_finale)
        result = "Pass" if note_finale >= 12 else "Fail"

        module_exists = False
        for module in module_data:
            if module["module_name"] == module_name:
                module_exists = True
                module["elements"].append([subject_name, controle, Exam, tp, note_finale, result])
                break
        
        if not module_exists:
            module_data.append({
                "module_name": module_name,
                "elements": [
                    [subject_name, controle, Exam, tp, note_finale, result]
                ]
            })

    cursor.close()
    db_connection.close()




    #*hadchi li jbna mn data base ta nhtoh f pdf   *****************
    # Generate PDF
    pdf = SimpleDocTemplate(output_file, pagesize=letter, topMargin=20, leftMargin=35, rightMargin=35)
    content = [Spacer(0, 5), create_header(), Spacer(1, 35), student_information(student_name, student_id), Spacer(1, 20)]

    for module in module_data:
        note_module = round(sum([element[4] for element in module["elements"]]) / len(module["elements"]), 2)
        module_table = create_module_table(module["module_name"], str(note_module) + "/20", 
                                           [["Subject Name", "Controle", "Final Exam", "TP", "Note Finale", "Result"]] + module["elements"])
        content.append(Spacer(1, 10))
        content.append(module_table)



    #*nhsbo not ta3 semestr o n htoha f pdf   *****************
    nots_semester = 0
    for i in student_notes:
        note = float(i.split('/')[0])  # Extract the numeric part before '/'
        nots_semester += note  # Add the numeric value to the total
    lenn= len(student_notes)
    if lenn>0:
        moy_semester = nots_semester / len(student_notes)
    else: 
        moy_semester = 0
    
    # Add semester note section to the PDF content
    content.append(Spacer(1, 20))
    content.append(add_semester_note_section(moy_semester))

    pdf.build(content)

def add_semester_note_section(moy_semester):
    """
    Adds a summary section at the end of the PDF content displaying the semester note.

    Args:
        moy_semester (float): The semester average note.

    Returns:
        Table: A table containing the semester note.
    """
    data = [
        ["Semester Note:", f"{moy_semester:.2f}/20"]
    ]

    table = Table(data, colWidths=[200, 200])
    style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 14),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.darkblue),
        ('BOX', (0, 0), (-1, -1), 1.5, colors.black),
        ('PADDING', (0, 0), (-1, -1), 10),
    ])
    table.setStyle(style)
    return table


#*hna salina l pdf part 

# Example Usage
#generate_student_report("S987654321", "Semester 1", "student_report_1.pdf")


#*nhsbo not ta3 semestr o n htoha f pdf   *****************



#*hadi wahd fonction ta n3tiwha chi class otatgol lina wach les semester li fih   *****************
def get_unique_semesters_by_class(class_name):
    """
    Executes a SQL query to retrieve unique module.semester for a specific class_name 
    from a NATURAL JOIN between 'module' and 'classes'.

    Args:
        class_name (str): The name of the class to filter by.

    Returns:
        list: A list of unique semesters retrieved from the database.
    """
    try:
        # Establish database connection
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pythone_pro"
        )
        cursor = db_connection.cursor()

        # SQL query with DISTINCT to ensure uniqueness
        query = (
            "SELECT DISTINCT module.semester "
            "FROM module NATURAL JOIN classes "
            "WHERE classes.class_name = %s;"
        )

        # Execute the query with the parameterized value
        cursor.execute(query, (class_name,))

        # Fetch all results
        semesters = cursor.fetchall()

        # Close the cursor and connection
        cursor.close()
        db_connection.close()

        # Return the results
        return [semester[0] for semester in semesters]  # Extract unique semester values

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return []

# Example usage
class_name = "Math 101"
unique_semesters = get_unique_semesters_by_class(class_name)
print(f"Semesters for class {class_name}: {unique_semesters}")


#*hadi wahd fonction ta n3tiwha 2 ta3 les pdf o tatjm3hom f pdf 1 (tatjm3hom f pdf 2 )  *****************
 


def merge_student_reports(pdf_files, output_file):
    """
    Merges multiple PDF files into a single PDF file.

    Args:
        pdf_files (list): List of file paths to the PDFs to merge.
        output_file (str): The path where the merged PDF will be saved.
    """
    merger = PdfMerger()
    for pdf_file in pdf_files:
        merger.append(pdf_file)  # Add each PDF to the merger
    merger.write(output_file)  # Save the merged file
    merger.close()


#*hadi fonction ta n3tiwha chi 9issem o ta n3tiwha ochi tilmid  otatdir creation dyal ga3 les note dyal had khona fhad l9issem   *****************

def generate_pdf_all_notes_of_students(class_name, student_id, output_merged_file):
    """
    Generates a merged PDF of all notes for a student across all semesters of a class.

    Args:
        class_name (str): The class name.
        student_id (str): The student ID.
        output_merged_file (str): The output file path for the merged PDF.
    """
    # Get the unique semesters for the class
    unique_semesters = get_unique_semesters_by_class(class_name)
    print (unique_semesters)
    
    # List to hold the individual student report PDF files
    student_reports = []
    
    # Generate reports for each semester
    for unique_semester in unique_semesters:
        # Generate the student report for this semester
        output_file = f"{student_id}report{unique_semester}.pdf"
        generate_student_report(student_id, unique_semester, output_file)
        student_reports.append(output_file)  

    # Merge the PDFs into one
    merge_student_reports(student_reports, output_merged_file)
    
    # Clean up: remove individual report files
    for report in student_reports:
        os.remove(report)

# Example usage:




#*hadi fonction ta n3tiwha chi 9issem o o atatgol lina ga3 talamid li ta i9raw fih    *****************


def get_students_by_class(class_name):
    """
    Retrieve all unique student IDs associated with a specific class.

    Args:
        class_name (str): The name of the class.

    Returns:
        list: A list of unique student IDs in the specified class.
    """
    try:
        # Establish database connection
        db_connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pythone_pro"
        )
        cursor = db_connection.cursor()

        # SQL query to fetch unique student IDs based on the class name
        query = """
        SELECT DISTINCT st.student_id, st.name
        FROM student st
        JOIN student_subject_information ssi ON ssi.student_id = st.student_id
        JOIN subject sb ON ssi.subject_id = sb.subject_id
        JOIN module mo ON mo.module_id = sb.module_id
        JOIN classes cl ON cl.class_id = mo.class_id
        WHERE cl.class_name = %s;
        """
        cursor.execute(query, (class_name,))
        results = cursor.fetchall()

        # Extract student IDs and names
        students = [{"student_id": row[0], "name": row[1]} for row in results]

        # Output result
        if students:
            print(f"Students in class '{class_name}':")
            for student in students:
                print(f"ID: {student['student_id']}, Name: {student['name']}")
        else:
            print(f"No students found in class '{class_name}'.")

        return students

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return []
    finally:
        if db_connection.is_connected():
            cursor.close()
            db_connection.close()

# Example Usage
#class_name_input = input("Enter the class name: ")
#student_ids = get_students_by_class(class_name_input)





#*ta hadi tatmergi lina 2 dyal les file   *****************

def merge_student_reports(pdf_files, output_file):
    """
    Merges multiple PDF files into a single PDF file.

    Args:
        pdf_files (list): List of file paths to the PDFs to merge.
        output_file (str): Path to save the merged PDF file.
    """
    merger = PdfMerger()

    for pdf in pdf_files:
        merger.append(pdf)
    
    merger.write(output_file)
    merger.close()
    print(f"Merged PDF saved to: {output_file}")




#hadi wahd l fonction ta n3tiwha class o semester otat 3tina ga3 les pdf ta3 had lhbss
def generate_and_merge_reports(class_name, semester, output_directory, merged_output_file):
    """
    Generates individual student reports and merges them incrementally into one PDF.

    Args:
        class_name (str): Name of the class.
        semester (str): Semester for the report.
        output_directory (str): Directory to save individual PDF files.
        merged_output_file (str): Path to save the final merged PDF file.
    """
    students = get_students_by_class(class_name)
    if not students:
        print("No students found in the class.")
        return
    clear_pdf_files(os.path.join(os.getcwd(), 'output'))
   
    # List to track generated PDF files
    generated_pdfs = []

    # Generate individual student PDFs
    for student in students:
        student_pdf = os.path.join(output_directory, f"{student['student_id']}_report.pdf")
        
        # Generate individual student PDF
        try:
            generate_student_report(student['student_id'], semester, student_pdf)
            generated_pdfs.append(student_pdf)
            print(f"Generated PDF for: {student['name']} (ID: {student['student_id']})")
        except Exception as e:
            print(f"Error generating PDF for student {student['student_id']}: {e}")

    # Merge all generated PDFs
    if generated_pdfs:
        try:
            merge_student_reports(generated_pdfs, merged_output_file)
            print(f"All student reports merged into: {merged_output_file}")
        except Exception as e:
            print(f"Error merging reports: {e}")
    else:
        print("No reports generated to merge.")


#*hadi wahd l fonction ta n3tiwha chi folder o tatmsh ga3 dfiles li fih   *****************

def clear_pdf_files(folder_path):
    """
    Deletes all PDF files in the specified folder.

    Args:
        folder_path (str): The path of the folder to clear PDF files from.
    """
    # Check if the folder exists
    if not os.path.exists(folder_path):
        print(f"The folder '{folder_path}' does not exist.")
        return
    
    # Find all PDF files in the folder
    pdf_files = glob.glob(os.path.join(folder_path, "*.pdf"))
    
    if not pdf_files:
        print("No PDF files found in the folder.")
        return

    # Delete each PDF file
    for pdf_file in pdf_files:
        try:
            os.remove(pdf_file)
            print(f"Deleted: {pdf_file}")
        except Exception as e:
            print(f"Could not delete {pdf_file}. Error: {e}")

    print("All PDF files have been cleared.")


'''
# Example usage
generate_and_merge_reports(
    "CS 101", 
    "Semester 1", 
    os.path.join(os.getcwd(), "output"), 
    os.path.join(os.getcwd(), "output", "student_report_1.pdf")
)
'''
if __name__ == "__main__":
    generate_student_report("S111111", "Semester 1", "student_report_2.pdf")
    
    '''
    generate_pdf_all_notes_of_students("Math 101", "S111111", "merged_class_report.pdf")
    '''
    #$$$$$ mbrouk hanta saliti 
    
    
    #&&&&&&&&&&&&&&&&&&&&&&!!!!!!!!
    generate_student_report("7777","Semester 1","student_report_2.pdf")
