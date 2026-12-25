
from db_connection import get_connection

try:
    connection = get_connection()

    print("MySQL Database Connected Successfully!")

    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM districts")
    districts = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM properties")
    properties = cursor.fetchone()[0]

    print("Total Districts:", districts)
    print("Total Properties:", properties)

    connection.close()

except Exception as e:
    print("Connection Error:", e)
