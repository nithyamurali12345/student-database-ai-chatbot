from database import SessionLocal, engine
import models

models.Base.metadata.create_all(bind=engine)

sample_students = [
    {
        "name": "Arjun Kumar",
        "age": 22,
        "gender": "Male",
        "email": "arjun@example.com",
        "course": "MCA",
        "department": "Computer Science",
        "year": 2,
        "marks": 78.5,
        "city": "Bengaluru"
    },
    {
        "name": "Priya Nair",
        "age": 21,
        "gender": "Female",
        "email": "priya@example.com",
        "course": "MCA",
        "department": "Computer Science",
        "year": 2,
        "marks": 88.0,
        "city": "Chennai"
    },
    {
        "name": "Rahul Verma",
        "age": 23,
        "gender": "Male",
        "email": "rahul@example.com",
        "course": "MBA",
        "department": "Management",
        "year": 2,
        "marks": 81.0,
        "city": "Mumbai"
    },
    {
        "name": "Meera Iyer",
        "age": 22,
        "gender": "Female",
        "email": "meera@example.com",
        "course": "MCA",
        "department": "Computer Science",
        "year": 2,
        "marks": 95.0,
        "city": "Chennai"
    },
    {
        "name": "Karthik Raj",
        "age": 21,
        "gender": "Male",
        "email": "karthik@example.com",
        "course": "BCA",
        "department": "Computer Applications",
        "year": 3,
        "marks": 72.0,
        "city": "Coimbatore"
    }
]

db = SessionLocal()

try:
    added = 0

    for student_data in sample_students:
        existing = (
            db.query(models.Student)
            .filter(
                models.Student.email == student_data["email"]
            )
            .first()
        )

        if existing is None:
            db.add(models.Student(**student_data))
            added += 1

    db.commit()

    print(f"Sample data ready. {added} new students added.")

finally:
    db.close()