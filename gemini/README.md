# School Management System (Python Pro)

This project is a School Timetable Management System powered by Gemini AI. It allows for the intelligent scheduling of classes, teachers, and rooms, ensuring no conflicts occur.

## Database Architecture

The application uses a MySQL database named `pythone_pro`. Below is the schema design aimed at supporting the timetable generation logic.

### Entity Relationship Diagram

```mermaid
erDiagram
    TEACHER ||--o{ TIMETABLE : "assigned to"
    CLASSES ||--o{ TIMETABLE : "has"
    CLASSES ||--o{ STUDENT : "contains"
    MODULE ||--o{ SUBJECT : "contains"
    SUBJECT ||--o{ TIMETABLE : "scheduled as"
    STUDENT ||--o{ NOTE : "receives"
    SUBJECT ||--o{ NOTE : "graded in"

    ADMIN {
        int admin_id PK
        string name
        string email
        string password
    }

    TEACHER {
        int teacher_id PK
        string name
        string email
        string phone_number
    }

    STUDENT {
        int student_id PK
        string name
        date date_of_birth
        string email
        string phone_number
        int class_id FK
    }

    CLASSES {
        int class_id PK
        string class_name
    }

    MODULE {
        int module_id PK
        string module_name
        string description
        string semester
    }

    SUBJECT {
        int subject_id PK
        string subject_name
        int module_id FK
    }

    NOTE {
        int note_id PK
        float controle
        float final_exam
        float moyenne
    }
```

### Table Definitions

Use the provided `insert_data.py` script to automatically generate these tables.

1.  **Admin**: `admin_id`, `name`, `email`, `phone_number`, `password`
2.  **Teacher**: `teacher_id`, `name`, `email`, `phone_number`, `password`
3.  **Student**: `student_id`, `name`, `date_of_birth`, `email`, `phone_number`, `password`, `class_id`
4.  **Classes**: `class_id`, `class_name`
5.  **Module**: `module_id`, `module_name`, `description`, `semester`
6.  **Subject**: `subject_id`, `subject_name`, `module_id`
7.  **Note**: `note_id`, `student_id`, `subject_id`, `controle`, `final_exam`, `tp`, `moyenne`
8.  **TimeTable**: `schedule_id`, `class_id`, `teacher_id`, `subject_id`, `day_of_week`, `start_time`, `end_time`

## Setup Instructions

1.  Ensure you have MySQL installed and running.
2.  Create a `.env` file with your `GEMINI_API_KEY`.
3.  Run the SQL script above to initialize your database.
4.  Run the application:
    ```bash
    python ai_studio_code.py
    ```
