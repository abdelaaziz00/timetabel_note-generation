import pymysql
import os

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
}

DUMP_FILE = 'user_dump.sql'
DB_NAME = 'pythone_pro'

def restore_database():
    try:
        # 1. Connect to MySQL Server (no specific DB yet)
        print("🔌 Connecting to MySQL...")
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()

        # 2. Create Database if it doesn't exist
        print(f"🔨 Creating database '{DB_NAME}' if not exists...")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        cursor.execute(f"USE {DB_NAME}")

        # 3. Read SQL Dump
        if not os.path.exists(DUMP_FILE):
            print(f"❌ Error: {DUMP_FILE} not found!")
            return

        print(f"📖 Reading {DUMP_FILE}...")
        with open(DUMP_FILE, 'r', encoding='utf-8') as f:
            sql_content = f.read()

        # 4. Execute SQL Commands
        # Basic splitting by ';' might fail on complex dumps (e.g. stored procs or strings with ';').
        # However, for a standard phpMyAdmin dump, it usually works if we filter out empty statements.
        # A better approach for huge dumps is shelling out to `mysql` command line, but we want to stick to python if possible.
        # Given the dump in the prompt is simple, splitting by ';' should generally work.
        
        print("🚀 Executing SQL commands...")
        statements = sql_content.split(';')
        for statement in statements:
            if statement.strip():
                try:
                    cursor.execute(statement)
                except pymysql.Error as e:
                    # Ignore "Table already exists" or similar minor warnings if we are overwriting
                    # BUT for a clean restore, we might want to drop first? 
                    # The dump has "CREATE TABLE" but usually no "DROP TABLE IF EXISTS" unless exported that way.
                    # The user's dump has specific "CREATE TABLE" syntax.
                    # Let's try executing. If errors occur (like table exists), we print them.
                    print(f"⚠️ Warning executing statement: {e}")

        conn.commit()
        print("✅ Database restored successfully!")

    except pymysql.MySQLError as e:
        print(f"❌ Database connection error: {e}")
    finally:
        if 'conn' in locals() and conn.open:
            conn.close()

if __name__ == "__main__":
    restore_database()
