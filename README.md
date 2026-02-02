# School Management System

## How to Run This Project

I have set up a simple script to handle everything for you.

### Option 1: The Easy Way (Windows Batch Script)

1.  **Double-click** the file named `run_project.bat` in this folder.
2.  Wait for the installation to finish.
3.  The application will start automatically.
4.  Open your web browser and go to: [http://127.0.0.1:5000](http://127.0.0.1:5000)

### Option 2: Manual Setup

If you prefer to run it manually using the terminal:

1.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Application**:
    ```bash
    python app.py
    ```

## Requirements

-   **Database**: You must have a MySQL database named `pythone_pro` running locally on port 3306 with user `root` and no password (or update `db.py` / `app.py` with your credentials).
-   **Python**: Python 3.8 is recommended (and configured in the run script).
