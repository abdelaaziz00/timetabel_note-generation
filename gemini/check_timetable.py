import pymysql

try:
    conn = pymysql.connect(host='localhost', user='root', password='', database='pythone_pro')
    cursor = conn.cursor()
    
    print("--- Schema of time_table ---")
    cursor.execute("DESCRIBE time_table")
    for row in cursor:
        print(row)
            
    conn.close()
except Exception as e:
    print(f"Error: {e}")
