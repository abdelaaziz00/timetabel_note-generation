import requests
import mysql.connector

def get_test_data():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='pythone_pro')
    cursor = conn.cursor(dictionary=True)
    
    # Get a class
    cursor.execute("SELECT class_id FROM classes LIMIT 1")
    cls = cursor.fetchone()
    if not cls:
        print("No classes found")
        return None
    class_id = cls['class_id']
    
    # Get subjects
    cursor.execute(f"SELECT subject_id FROM subject JOIN module ON subject.module_id = module.module_id WHERE module.class_id = {class_id}")
    subjects = cursor.fetchall()
    
    data = {
        'class_id': class_id,
        'constraints': 'Debug Test Constraint',
    }
    
    for sub in subjects:
        data[f'hours_{sub["subject_id"]}'] = "2h Cours"
        
    return data

def test_request():
    try:
        # Check if server is up
        print("Checking server health...")
        try:
            r = requests.get('http://127.0.0.1:5000/')
            print(f"Server root status: {r.status_code}")
        except Exception as e:
            print(f"Server not reachable: {e}")
            return

        data = get_test_data()
        if not data:
            return

        print(f"Sending POST to /ai_generate with data: {data}")
        response = requests.post('http://127.0.0.1:5000/ai_generate', data=data)
        
        print(f"Response Status: {response.status_code}")
        
        # Check for flash messages in HTML
        lower_text = response.text.lower()
        if "gemini api key not found" in lower_text:
            print("❌ FAILURE: Gemini API Key not found error detected.")
        elif "success!" in lower_text:
            print("✅ SUCCESS: Success message detected.")
        elif "ai failed" in lower_text:
            print("❌ FAILURE: AI Failed message detected.")
        else:
             print("⚠️ UNKNOWN RESULT: No obvious flash message found. Printing start of body:")
             print(response.text[:1000])

        
    except Exception as e:
        print(f"Test failed: {e}")

if __name__ == "__main__":
    test_request()
