from fastapi import FastAPI
import psycopg2

app = FastAPI()

connection=psycopg2.connect(
    host='localhost',
    port='5433',
    database='postgres',
    user='postgres',
    password='pranshu'
)
#Get all students
@app.get('/students')
def get_all_students():
    cursor=connection.cursor()         #used to execute the query
    cursor.execute('SELECT * FROM students')
    rows=cursor.fetchall()
    print(rows)
    result=[]
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    return result
