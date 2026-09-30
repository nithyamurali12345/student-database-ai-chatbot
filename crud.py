from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

import models
import schemas


# CREATE - Add a new student
def create_student(db: Session, student: schemas.StudentCreate):

    # Check whether the email already exists
    existing_student = (
        db.query(models.Student)
        .filter(models.Student.email == student.email)
        .first()
    )

    if existing_student:
        return None

    db_student = models.Student(**student.model_dump())

    try:
        db.add(db_student)
        db.commit()
        db.refresh(db_student)

        return db_student

    except IntegrityError:
        db.rollback()
        return None


# READ - Get all students
def get_students(db: Session):
    return db.query(models.Student).all()


# READ - Get one student by ID
def get_student(db: Session, student_id: int):

    return (
        db.query(models.Student)
        .filter(models.Student.id == student_id)
        .first()
    )


# UPDATE - Update an existing student
def update_student(
    db: Session,
    student_id: int,
    student: schemas.StudentUpdate
):

    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    # Prevent another student from using the same email
    duplicate_email = (
        db.query(models.Student)
        .filter(
            models.Student.email == student.email,
            models.Student.id != student_id
        )
        .first()
    )

    if duplicate_email:
        return "duplicate_email"

    for key, value in student.model_dump().items():
        setattr(db_student, key, value)

    try:
        db.commit()
        db.refresh(db_student)

        return db_student

    except IntegrityError:
        db.rollback()
        return "duplicate_email"


# DELETE - Delete a student
def delete_student(db: Session, student_id: int):

    db_student = get_student(db, student_id)

    if db_student is None:
        return None

    db.delete(db_student)
    db.commit()

    return db_student