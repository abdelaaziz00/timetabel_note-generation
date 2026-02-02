import mysql.connector  # Import MySQL connector module
from mysql.connector import Error  # Optional: Import Error for specific exception handling

# Database configuration
config = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'pythone_pro'  # Replace with your database name
}

def fetch_all_records(table_name, query, params=None):
    """
    Fetch all records from the specified table using the provided query.

    Args:
        table_name (str): Table name for logging/reference.
        query (str): SQL query to execute.

    Returns:
        list: List of dictionaries containing query results.
        dict: Error message in case of failure.
    """
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params) if params else cursor.execute(query)
        results = cursor.fetchall()
        return results
    except mysql.connector.Error as err:
        return {"error": f"Error fetching records from '{table_name}': {str(err)}"}
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

def execute_query(query, params=None, fetch=True):
    """
    Executes a query on the database. It can be used for both SELECT and non-SELECT queries.

    Args:
        query (str): The SQL query to execute.
        params (tuple): Parameters for the SQL query.
        fetch (bool): If True, fetch the results (used for SELECT queries). If False, execute the query without fetching (used for INSERT, UPDATE, DELETE).

    Returns:
        list or str: The result of the query (list of records for SELECT, or success/error message for non-SELECT).
    """
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params) if params else cursor.execute(query)

        if fetch:
            return cursor.fetchall() if cursor.rowcount > 0 else []
        else:
            conn.commit()
            return "Query executed successfully"
    except mysql.connector.Error as err:
        return f"Error: {err}"
    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()



