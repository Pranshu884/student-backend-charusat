from fastapi import FastAPI,HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Allows all origins
    allow_credentials=False,      # Must stay False when using "*"
    allow_methods=["*"],          # Allows all HTTP methods
    allow_headers=["*"],          # Allows all headers
)
# connection=psycopg2.connect(
#     host='localhost',
#     port='5433',
#     database='postgres',
#     user='postgres',
#     password='pranshu'
# )
connection=psycopg2.connect(os.getenv('DATABASE_URL'))
class Student(BaseModel):
    id:int = None
    name:str = None
    course:str = None

#Get all students
@app.get('/students')
def get_all_students():
    cursor=connection.cursor()         #used to execute the query
    cursor.execute('SELECT * FROM students')
    rows=cursor.fetchall()
    result=[]
    for row in rows:
        result.append({
            'id': row[0],
            'name': row[1],
            'course': row[2]
        })
    cursor.close()
    return result

@app.get('/students/{id}')
def get_single_student(id):
    try:
        cursor=connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s', (id,))
        row=cursor.fetchone()
        return{
            'id': row[0],
            'name': row[1],
            'course': row[2]
        }
    except:
        raise HTTPException(status_code=404,detail='ID not found')

    

#Create Student Record
@app.post('/students')
def create_student_record(student:Student):
    try:
        cursor=connection.cursor()
        cursor.execute('INSERT INTO students VALUES (%s,%s,%s)',(student.id,student.name,student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail="Student Record Successfully Created")
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400,detail="ID Already exists")

@app.get('/health')
def health_check():
        return {
        "status": "healthy",
        "message": "Student Management API is running"
    }
#Update Student Record
@app.put('/students/{id}')
def update__student_record(id :int,student : Student):
    try:
        cursor=connection.cursor()
        cursor.execute("UPDATE students SET id=%s,name=%s,course=%s WHERE id=%s",(student.id,student.name,student.course,id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404,detail="Invalid ID")
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail="Record updated successfully")
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400,detail="New ID already exists")


#Partial Update
@app.patch('/students/{id}')
def partial_update(id :int,student : Student):
        cursor=connection.cursor()
        if(student.id != None):
            cursor.execute("UPDATE students SET id=%s WHERE id=%s",(student.id,id))
        if(student.name != None):
            cursor.execute("UPDATE students SET name=%s WHERE id=%s",(student.name,id))
        if(student.course != None):
            cursor.execute("UPDATE students SET course=%s WHERE id=%s",(student.course,id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404,detail="Invalid ID")
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200,detail="Record Partially Updated")


#Delete Student Record
@app.delete('/students/{id}')
def delete_student_record(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM students WHERE id=%s", (id,))

        if cursor.rowcount == 0:
            cursor.close()
            raise HTTPException(status_code=404, detail="Invalid ID")

        connection.commit()
        cursor.close()
        return {"detail": "Record deleted successfully"}

    except psycopg2.Error:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=500, detail="Database error")

