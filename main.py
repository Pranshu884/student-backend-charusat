
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from contextlib import closing
import psycopg2
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = FastAPI()

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database Connection
def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise RuntimeError("DATABASE_URL is not configured")

    return psycopg2.connect(database_url)


# Student Model
class Student(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    course: Optional[str] = None


# GET - All Students
@app.get("/students")
def get_all_students():
    try:
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT * FROM students")
                rows = cursor.fetchall()

                return [
                    {
                        "id": row[0],
                        "name": row[1],
                        "course": row[2]
                    }
                    for row in rows
                ]

    except psycopg2.Error as e:
        print("GET DATABASE ERROR:", repr(e))
        raise HTTPException(status_code=500, detail="Database error")


# GET - Single Student
@app.get("/students/{id}")
def get_single_student(id: int):
    try:
        with closing(get_connection()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT * FROM students WHERE id=%s",
                    (id,)
                )

                row = cursor.fetchone()

                if row is None:
                    raise HTTPException(
                        status_code=404,
                        detail="ID not found"
                    )

                return {
                    "id": row[0],
                    "name": row[1],
                    "course": row[2]
                }

    except HTTPException:
        raise

    except psycopg2.Error as e:
        print("GET SINGLE DATABASE ERROR:", repr(e))
        raise HTTPException(status_code=500, detail="Database error")


# POST - Create Student
@app.post("/students")
def create_student_record(student: Student):

    if student.id is None or student.name is None or student.course is None:
        raise HTTPException(
            status_code=422,
            detail="ID, name and course are required"
        )

    try:
        with closing(get_connection()) as connection:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        INSERT INTO students (id, name, course)
                        VALUES (%s, %s, %s)
                        """,
                        (student.id, student.name, student.course)
                    )

        return {
            "detail": "Student Record Successfully Created"
        }

    except psycopg2.IntegrityError as e:
        print("ADD INTEGRITY ERROR:", repr(e))
        raise HTTPException(
            status_code=400,
            detail="Student ID already exists or violates a database constraint"
        )

    except psycopg2.Error as e:
        print("ADD DATABASE ERROR:", repr(e))
        print("ADD ERROR CODE:", e.pgcode)
        raise HTTPException(
            status_code=500,
            detail="Database error"
        )


# HEALTH CHECK
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Student Management API is running"
    }


# PUT - Update Student
@app.put("/students/{id}")
def update_student_record(id: int, student: Student):

    if student.id is None or student.name is None or student.course is None:
        raise HTTPException(
            status_code=422,
            detail="ID, name and course are required"
        )

    try:
        with closing(get_connection()) as connection:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        UPDATE students
                        SET id=%s, name=%s, course=%s
                        WHERE id=%s
                        """,
                        (
                            student.id,
                            student.name,
                            student.course,
                            id
                        )
                    )

                    if cursor.rowcount == 0:
                        raise HTTPException(
                            status_code=404,
                            detail="Invalid ID"
                        )

        return {
            "detail": "Record updated successfully"
        }

    except HTTPException:
        raise

    except psycopg2.IntegrityError as e:
        print("UPDATE INTEGRITY ERROR:", repr(e))
        raise HTTPException(
            status_code=400,
            detail="New ID already exists or violates a database constraint"
        )

    except psycopg2.Error as e:
        print("UPDATE DATABASE ERROR:", repr(e))
        print("UPDATE ERROR CODE:", e.pgcode)
        raise HTTPException(
            status_code=500,
            detail="Database error"
        )


# PATCH - Partial Update
@app.patch("/students/{id}")
def partial_update(id: int, student: Student):

    updates = student.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No fields provided"
        )

    if any(value is None for value in updates.values()):
        raise HTTPException(
            status_code=422,
            detail="Fields cannot be null"
        )

    allowed_fields = {"id", "name", "course"}

    if not set(updates).issubset(allowed_fields):
        raise HTTPException(
            status_code=400,
            detail="Invalid fields"
        )

    try:
        with closing(get_connection()) as connection:
            with connection:
                with connection.cursor() as cursor:

                    set_clause = ", ".join(
                        f"{field}=%s" for field in updates
                    )

                    values = list(updates.values()) + [id]

                    cursor.execute(
                        f"UPDATE students SET {set_clause} WHERE id=%s",
                        values
                    )

                    if cursor.rowcount == 0:
                        raise HTTPException(
                            status_code=404,
                            detail="Invalid ID"
                        )

        return {
            "detail": "Record Partially Updated"
        }

    except HTTPException:
        raise

    except psycopg2.IntegrityError as e:
        print("PATCH INTEGRITY ERROR:", repr(e))
        raise HTTPException(
            status_code=400,
            detail="ID already exists or violates a database constraint"
        )

    except psycopg2.Error as e:
        print("PATCH DATABASE ERROR:", repr(e))
        print("PATCH ERROR CODE:", e.pgcode)
        raise HTTPException(
            status_code=500,
            detail="Database error"
        )


# DELETE - Delete Student
@app.delete("/students/{id}")
def delete_student_record(id: int):

    try:
        with closing(get_connection()) as connection:
            with connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM students WHERE id=%s",
                        (id,)
                    )

                    if cursor.rowcount == 0:
                        raise HTTPException(
                            status_code=404,
                            detail="Invalid ID"
                        )

        return {
            "detail": "Record deleted successfully"
        }

    except HTTPException:
        raise

    except psycopg2.Error as e:
        print("DELETE DATABASE ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail="Database error"
        )
