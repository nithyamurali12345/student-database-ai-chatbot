import os
import json
from typing import TypedDict

from dotenv import load_dotenv
from google import genai
from langgraph.graph import StateGraph, START, END
from sqlalchemy import func

from database import SessionLocal
import models


# -------------------------------------------------
# GEMINI CONFIGURATION
# -------------------------------------------------

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=GEMINI_API_KEY)


# -------------------------------------------------
# LANGGRAPH STATE
# -------------------------------------------------

class ChatState(TypedDict):
    question: str
    intent: str
    city: str
    course: str
    department: str
    student_name: str
    field: str
    comparison: str
    marks_value: float
    database_result: str
    answer: str


# -------------------------------------------------
# NODE 1 - UNDERSTAND USER QUESTION
# -------------------------------------------------

def identify_intent(state: ChatState):

    prompt = f"""
You are an intent classifier for a Student Database
Management System.

Analyze the user's question.

Return ONLY valid JSON using this structure:

{{
    "intent": "",
    "city": "",
    "course": "",
    "department": "",
    "student_name": "",
    "field": "",
    "comparison": "",
    "marks_value": 0
}}

Allowed intents:

student_count
gender_count
highest_marks
average_marks
all_students
city_students
course_students
department_students
marks_filter
student_detail
unknown

Allowed student-detail fields:

marks
email
course
department
year
age
gender
city

Rules:

student_count:
Questions asking for the total number of students.

gender_count:
Questions asking for male/female student counts.

highest_marks:
Questions about the topper, highest marks,
top score or best-scoring student.

average_marks:
Questions asking for average student marks.

all_students:
Questions asking to list/show all students.

city_students:
Questions about students from a particular city.
Put the city into "city".

course_students:
Questions about students studying a particular course.
Put the course into "course".

department_students:
Questions about students belonging to a department.
Put the department into "department".

marks_filter:
Questions asking for students above, below or equal
to a particular mark.

For marks_filter:
comparison must be one of:
above
below
equal

Put the numeric mark into marks_value.

student_detail:
Questions asking for one particular student's marks,
email, course, department, year, age, gender or city.

For student_detail:
Put the student's name into "student_name".
Put the requested field into "field".

unknown:
Anything outside the supported database queries.

Do not invent missing values.
For values that are not needed, use an empty string
or 0 for marks_value.

User question:
{state["question"]}

Return JSON only.
"""

    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt
    )

    try:

        response_text = interaction.output_text.strip()

        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "")
        response_text = response_text.strip()

        data = json.loads(response_text)

        intent = data.get("intent", "unknown")
        city = data.get("city", "")
        course = data.get("course", "")
        department = data.get("department", "")
        student_name = data.get("student_name", "")
        field = data.get("field", "")
        comparison = data.get("comparison", "")

        try:
            marks_value = float(data.get("marks_value", 0))
        except (TypeError, ValueError):
            marks_value = 0

    except Exception:

        intent = "unknown"
        city = ""
        course = ""
        department = ""
        student_name = ""
        field = ""
        comparison = ""
        marks_value = 0

    allowed_intents = {
        "student_count",
        "gender_count",
        "highest_marks",
        "average_marks",
        "all_students",
        "city_students",
        "course_students",
        "department_students",
        "marks_filter",
        "student_detail",
        "unknown"
    }

    if intent not in allowed_intents:
        intent = "unknown"

    return {
        "intent": intent,
        "city": city,
        "course": course,
        "department": department,
        "student_name": student_name,
        "field": field,
        "comparison": comparison,
        "marks_value": marks_value
    }


# -------------------------------------------------
# NODE 2 - READ VERIFIED DATA FROM SQLITE
# -------------------------------------------------

def read_database(state: ChatState):

    db = SessionLocal()

    try:

        intent = state["intent"]

        # TOTAL STUDENTS
        if intent == "student_count":

            count = db.query(models.Student).count()

            result = f"Total students: {count}."


        # GENDER COUNTS
        elif intent == "gender_count":

            male_count = (
                db.query(models.Student)
                .filter(func.lower(models.Student.gender) == "male")
                .count()
            )

            female_count = (
                db.query(models.Student)
                .filter(func.lower(models.Student.gender) == "female")
                .count()
            )

            result = (
                f"Male students: {male_count}. "
                f"Female students: {female_count}."
            )


        # HIGHEST MARKS
        elif intent == "highest_marks":

            student = (
                db.query(models.Student)
                .order_by(models.Student.marks.desc())
                .first()
            )

            if student:

                result = (
                    f"Highest marks: {student.name} "
                    f"with {student.marks} marks."
                )

            else:

                result = "No students are available."


        # AVERAGE MARKS
        elif intent == "average_marks":

            average = db.query(
                func.avg(models.Student.marks)
            ).scalar()

            if average is not None:

                result = (
                    f"Average student marks: "
                    f"{round(float(average), 2)}."
                )

            else:

                result = "No students are available."


        # ALL STUDENTS
        elif intent == "all_students":

            students = db.query(models.Student).all()

            if students:

                result = "; ".join(
                    [
                        (
                            f"{student.name}, "
                            f"{student.course}, "
                            f"{student.department}, "
                            f"{student.city}, "
                            f"{student.marks} marks"
                        )
                        for student in students
                    ]
                )

            else:

                result = "No students are available."


        # CITY FILTER
        elif intent == "city_students":

            city = state["city"].strip()

            if not city:

                result = "No city was provided."

            else:

                students = (
                    db.query(models.Student)
                    .filter(models.Student.city.ilike(city))
                    .all()
                )

                if students:

                    result = "; ".join(
                        [
                            (
                                f"{student.name}, "
                                f"{student.course}, "
                                f"{student.marks} marks, "
                                f"from {student.city}"
                            )
                            for student in students
                        ]
                    )

                else:

                    result = (
                        f"No students from {city} were found."
                    )


        # COURSE FILTER
        elif intent == "course_students":

            course = state["course"].strip()

            if not course:

                result = "No course was provided."

            else:

                students = (
                    db.query(models.Student)
                    .filter(models.Student.course.ilike(course))
                    .all()
                )

                if students:

                    result = "; ".join(
                        [
                            (
                                f"{student.name}, "
                                f"{student.course}, "
                                f"{student.marks} marks"
                            )
                            for student in students
                        ]
                    )

                else:

                    result = (
                        f"No students studying {course} were found."
                    )


        # DEPARTMENT FILTER
        elif intent == "department_students":

            department = state["department"].strip()

            if not department:

                result = "No department was provided."

            else:

                students = (
                    db.query(models.Student)
                    .filter(
                        models.Student.department.ilike(department)
                    )
                    .all()
                )

                if students:

                    result = "; ".join(
                        [
                            (
                                f"{student.name}, "
                                f"{student.department}, "
                                f"{student.marks} marks"
                            )
                            for student in students
                        ]
                    )

                else:

                    result = (
                        f"No students in the {department} "
                        f"department were found."
                    )


        # MARKS FILTER
        elif intent == "marks_filter":

            comparison = state["comparison"]
            marks_value = state["marks_value"]

            query = db.query(models.Student)

            if comparison == "above":

                students = query.filter(
                    models.Student.marks > marks_value
                ).all()

            elif comparison == "below":

                students = query.filter(
                    models.Student.marks < marks_value
                ).all()

            elif comparison == "equal":

                students = query.filter(
                    models.Student.marks == marks_value
                ).all()

            else:

                students = []
                result = (
                    "The marks comparison was not understood."
                )

            if comparison in {"above", "below", "equal"}:

                if students:

                    result = "; ".join(
                        [
                            (
                                f"{student.name}: "
                                f"{student.marks} marks"
                            )
                            for student in students
                        ]
                    )

                else:

                    result = (
                        f"No students were found with marks "
                        f"{comparison} {marks_value}."
                    )


        # INDIVIDUAL STUDENT DETAIL
        elif intent == "student_detail":

            student_name = state["student_name"].strip()
            requested_field = state["field"].strip()

            allowed_fields = {
                "marks",
                "email",
                "course",
                "department",
                "year",
                "age",
                "gender",
                "city"
            }

            if requested_field not in allowed_fields:

                result = (
                    "That student information is not supported."
                )

            elif not student_name:

                result = "No student name was provided."

            else:

                student = (
                    db.query(models.Student)
                    .filter(
                        models.Student.name.ilike(student_name)
                    )
                    .first()
                )

                if student:

                    value = getattr(
                        student,
                        requested_field
                    )

                    result = (
                        f"Student: {student.name}. "
                        f"{requested_field}: {value}."
                    )

                else:

                    result = (
                        f"No student named {student_name} "
                        f"was found."
                    )


        # UNSUPPORTED QUERY
        else:

            result = (
                "The requested information is not supported "
                "by the chatbot yet."
            )

        return {
            "database_result": result
        }

    finally:

        db.close()


# -------------------------------------------------
# NODE 3 - CREATE NATURAL-LANGUAGE RESPONSE
# -------------------------------------------------

def generate_answer(state: ChatState):

    prompt = f"""
You are the conversational assistant for a
Student Database Management System.

User question:
{state["question"]}

Verified result from the SQLite student database:
{state["database_result"]}

Answer the user's question using ONLY the verified
database result.

Rules:

1. Do not invent student information.
2. Do not change numerical values.
3. Do not claim information that is not present in
   the verified database result.
4. If the requested information is unavailable,
   unsupported or no matching student exists,
   clearly say so.
5. Keep the answer concise and clear.
"""

    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt
    )

    return {
        "answer": interaction.output_text.strip()
    }


# -------------------------------------------------
# BUILD LANGGRAPH WORKFLOW
# -------------------------------------------------

workflow = StateGraph(ChatState)

workflow.add_node(
    "identify_intent",
    identify_intent
)

workflow.add_node(
    "read_database",
    read_database
)

workflow.add_node(
    "generate_answer",
    generate_answer
)

workflow.add_edge(
    START,
    "identify_intent"
)

workflow.add_edge(
    "identify_intent",
    "read_database"
)

workflow.add_edge(
    "read_database",
    "generate_answer"
)

workflow.add_edge(
    "generate_answer",
    END
)

chatbot_graph = workflow.compile()


# -------------------------------------------------
# REUSABLE FUNCTION FOR FASTAPI
# -------------------------------------------------

def ask_chatbot(question: str):

    result = chatbot_graph.invoke({
        "question": question,
        "intent": "",
        "city": "",
        "course": "",
        "department": "",
        "student_name": "",
        "field": "",
        "comparison": "",
        "marks_value": 0,
        "database_result": "",
        "answer": ""
    })

    return result["answer"]


# -------------------------------------------------
# OPTIONAL TERMINAL TEST
# -------------------------------------------------

if __name__ == "__main__":

    question = input(
        "Ask a question about the student database: "
    )

    answer = ask_chatbot(question)

    print("\nChatbot:", answer)