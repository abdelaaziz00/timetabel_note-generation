import mysql.connector
import os
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import Image
import mysql.connector  


def connect_to_db():
    try:
        return mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="pythone_pro"
        )
    except mysql.connector.Error as err:

        print(f"Erreur de connexion à la base de données : {err}")
        return None


# HADI WAHD FONCTION LI TA N3TIWHA  IDCLASS P TAT3TINA GA3 DATA TA3 LES COUR LI KAYNIN L HAD ZBEL 
def fetch_schedule(class_id):
    db = connect_to_db()
    if not db:
        return []

    try:
        cursor = db.cursor(dictionary=True)
        query = """
        SELECT 
            tt.jour,
            TIME_FORMAT(tt.course_time, '%H:%i') AS course_time,
            s.subject_name AS cours,
            tt.course_type AS type_cours,
            t.name AS professeur,
            tt.salle,
            c.class_name,
            tt.groupe AS groupe
        FROM time_table tt
        LEFT JOIN subject s ON tt.subject_id = s.subject_id
        LEFT JOIN teatcher t ON s.admin_id2 = t.admin_id2
        LEFT JOIN classes c ON s.module_id = c.class_id
        WHERE c.class_id = %s
        ORDER BY FIELD(tt.jour, 'lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi'), tt.course_time
        """
        cursor.execute(query, (class_id,))
        rows = cursor.fetchall()
        return rows
    except mysql.connector.Error as err:
        print(f"Erreur lors de l'exécution de la requête : {err}")
        return []
    finally:
        if db.is_connected():
            db.close()




# HADI WAHD FONCTION LHADAF HOWA TRED LINA NAME DYAL CLASS 
def fetch_class_name(class_id):
    
    db = connect_to_db()
    if not db:
        return "Classe inconnue"

    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT class_name FROM classes WHERE class_id = %s"
        cursor.execute(query, (class_id,))  
        result = cursor.fetchone()
        return result['class_name'] if result else "Classe inconnue"
    except mysql.connector.Error as err:
        print(f"Erreur lors de la récupération du nom de la classe : {err}")
        return "Classe inconnue"
    finally:
        if db.is_connected():
            db.close()

print(fetch_class_name(1))



def generate_pdf_schedule(class_id, filename="emploi_du_temps.pdf"):
    # Ensure directory exists if filename contains a path
    directory = os.path.dirname(filename)
    if directory and not os.path.exists(directory):
        os.makedirs(directory)

    # Styles
    styles = getSampleStyleSheet()
    title_style = styles['Title']
    normal_style = styles['Normal']

    # Fetch class name
    class_name = fetch_class_name(class_id)
    db_data = fetch_schedule(class_id)

    if class_id is None:
        print("Impossible de générer le PDF : ID de la classe introuvable.")
        return

    # HADI HIYA L PARTIYA DYAL HEDER 
    image_left = os.path.join(os.getcwd(), 'images', 'ibenzouherlogo.webp')
    image_right = os.path.join(os.getcwd(), 'images', 'log.png')

    # Header Table
    header_data = [
        [Image(image_left, width=100, height=100), "", Image(image_right, width=250, height=100)],
    ]
    header_table = Table(header_data, colWidths=[100, 300, 150])
    header_style = TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('SPAN', (1, 0), (1, 0)),  
    ])
    header_table.setStyle(header_style)

    # Title and school year
    title = f"Emploi du Temps - {class_name}"
    school_year = "Année scolaire : 2024-2025"

    # Table Data
    data = [
        ['Jour', '8:30-10:15', '10:30-12:15', '14:30-16:15', '16:30-18:15'],
    ]
    jours = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi']
    horaires = ['08:30', '10:30', '14:30', '16:30']
    schedule = {jour: [[] for _ in horaires] for jour in jours}

    if not db_data:
        print("Aucune donnée disponible pour générer le PDF.")
        return

    for row in db_data:
        jour = row["jour"].lower()
        course_time = row['course_time']
        cours_info = f"{row['cours']} ({row['type_cours']})"
        professor_info = f"Prof: {row['professeur']}"
        room_info = f"Salle: {row['salle']}"
        group_info = f"Groupe: {row['groupe']}" if row['type_cours'].lower() == 'tp' else ""
        full_info = f"{cours_info}\n{professor_info}\n{room_info}"
        if group_info:
            full_info += f"\n{group_info}"
        if jour in schedule and course_time in horaires:
            slot_index = horaires.index(course_time)
            schedule[jour][slot_index].append(full_info)

    for jour in jours:
        row = [jour.capitalize()]
        for cours_list in schedule[jour]:
            if len(cours_list) > 1:
                courses_with_lines = []
                for i, cours in enumerate(cours_list):
                    courses_with_lines.append(cours)
                    if i < len(cours_list) - 1:
                        courses_with_lines.append('_' * 27)
                row.append("\n".join(courses_with_lines))
            elif len(cours_list) == 1:
                row.append(cours_list[0])
            else:
                row.append("")
        data.append(row)

    table = Table(data, colWidths=[100, 150, 150, 150, 150])
    dynamic_styles = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.green),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 1), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('BACKGROUND', (0, 1), (0, -1), colors.lightgrey),
    ]
    for row_idx, row in enumerate(data[1:], start=1):
        for col_idx, cell in enumerate(row[1:], start=1):
            if "tp" in cell:
                dynamic_styles.append(('BACKGROUND', (col_idx, row_idx), (col_idx, row_idx), colors.green))
            elif "td" in cell or "Cours" in cell:
                dynamic_styles.append(('BACKGROUND', (col_idx, row_idx), (col_idx, row_idx), colors.brown))
    table.setStyle(TableStyle(dynamic_styles))

    pdf = SimpleDocTemplate(filename, pagesize=landscape(letter),topMargin=20,leftMargin=35, rightMargin=35)
    elements = [
        header_table,  
        Spacer(1, 50),
        Paragraph(title, title_style),
        Spacer(1, 12),
        table,
        Spacer(1, 20),
        Paragraph(school_year, normal_style)
    ]
    pdf.build(elements)
    print(f"Le fichier PDF '{filename}' a été généré avec succès.")



if __name__ == "__main__":
    #HADA INDEX LI TA N3RFO BIH FIN SALA L CODE BACH LA HTAJINA HAD L FILE N9LBO 3LA HAD INDEX NMSHO GA3 DAKCHI LI MORAH O NKTBO HAD ZBEL BACH N3YTO 3LA FUNCTION 
    
    #--------------------------------------------->
    generate_pdf_schedule(1)
