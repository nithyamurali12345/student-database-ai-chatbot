# Student Database Management System with Conversational AI

## Project Overview

This project is a modular backend application for managing student records using FastAPI and SQLite.

It provides REST API-based CRUD operations and integrates a conversational AI chatbot using Google's Gemini API and LangGraph.

The chatbot allows users to ask natural-language questions about student information. Gemini is used to understand the user's request, while controlled Python and SQLAlchemy operations retrieve verified information from the SQLite database.

---

## System Architecture

The following diagram illustrates the interaction between the FastAPI backend, LangGraph workflow, Gemini API and SQLite database.

![Student Database AI Chatbot Architecture](student_database_ai_chatbot_architecture_refined%20(1).png)

---


## Objectives

The project demonstrates:

- Modular Python backend development
- FastAPI REST API development
- Student CRUD operations
- SQLite database integration
- SQLAlchemy ORM
- Pydantic request and response validation
- Swagger API documentation
- Gemini API integration
- LangGraph-based AI workflow
- Natural-language database querying
- Secure API-key management using environment variables
- Backend service execution using Uvicorn

---

## Technology Stack

- Python 3.11
- FastAPI
- Uvicorn
- SQLite
- SQLAlchemy
- Pydantic
- Google Gemini API
- LangGraph
- python-dotenv
- VS Code

---

## Project Structure

student_management_project/

- main.py - FastAPI application and API endpoints
- database.py - SQLite and SQLAlchemy database configuration
- models.py - Student database model
- schemas.py - Pydantic request and response schemas
- crud.py - Student CRUD operations
- chatbot.py - Gemini and LangGraph conversational AI workflow
- requirements.txt - Python dependencies
- .env - Gemini API key (not included in source control)
- .gitignore - Files excluded from source control
- README.md - Project documentation

---

## Student Data Model

Each student record contains:

- ID
- Name
- Age
- Gender
- Email
- Course
- Department
- Year
- Marks
- City

---

## CRUD Operations

The backend supports the four primary CRUD operations.

### Create

POST /students

Creates a new student record.

### Read

GET /students

Returns all student records.

GET /students/{student_id}

Returns a specific student using the student ID.

### Update

PUT /students/{student_id}

Updates an existing student record.

### Delete

DELETE /students/{student_id}

Deletes a student record.

---

## Conversational AI Chatbot

The application provides:

POST /chat

The chatbot accepts natural-language questions about the student database.

Example request:

{
  "question": "Who is the topper?"
}

The chatbot supports queries including:

- Total number of students
- Male and female student counts
- Highest-scoring student
- Average marks
- Listing students
- Students from a particular city
- Students from a particular course
- Students from a particular department
- Students above, below, or equal to a specified mark
- Individual student information such as marks, email, course, department, year, age, gender, and city

---

## AI Workflow

The conversational workflow is:

User Question
    ↓
FastAPI /chat
    ↓
LangGraph
    ↓
Gemini Intent Understanding
    ↓
Controlled Database Query
    ↓
SQLite Student Database
    ↓
Verified Database Result
    ↓
Gemini Natural-Language Response
    ↓
User

Gemini does not directly modify the student database through the chatbot.

Database access is performed through controlled application logic.

---

## LangGraph Workflow

LangGraph coordinates the chatbot using three primary nodes:

1. identify_intent
   - Uses Gemini to understand the user's natural-language question.
   - Extracts information such as city, course, department, student name, requested field, marks threshold, and comparison type.

2. read_database
   - Performs controlled read operations against SQLite.
   - Retrieves only the information required for the identified intent.

3. generate_answer
   - Uses Gemini to convert the verified database result into a concise natural-language response.

Workflow:

START → identify_intent → read_database → generate_answer → END

---

## Security

The Gemini API key is stored in a `.env` file instead of being hardcoded in the Python source code.

Example:

GEMINI_API_KEY=your_api_key

The `.env` file is excluded through `.gitignore`.

The following files/directories are ignored:

.env
venv/
__pycache__/
*.db

API keys should never be uploaded to public repositories.

---

## Vector Database Exploration

A vector database is useful when an AI system needs semantic similarity search across large amounts of unstructured information such as documents, notes, PDFs, policies, or text embeddings.

This Student Database Management System primarily contains structured attributes such as name, course, department, marks, gender, and city.

For these structured records, SQLite and SQLAlchemy provide direct and efficient filtering, aggregation, and retrieval.

Therefore, the current prototype uses SQLite as its operational database rather than introducing an unnecessary vector database.

A future extension could use a vector database for semantic search over unstructured student-related information such as:

- Student documents
- Academic notes
- Feedback
- Project descriptions
- Institutional policies
- Knowledge-base documents

This demonstrates where vector database technology could complement the existing relational database architecture.

---

## Installation

Create and activate a Python virtual environment.

Install the required dependencies:

pip install -r requirements.txt

Create a `.env` file in the project root and add the Gemini API key:

GEMINI_API_KEY=your_api_key

---

## Running the Application

Start the FastAPI application using:

uvicorn main:app --reload

The application runs locally at:

http://127.0.0.1:8000

Swagger API documentation is available at:

http://127.0.0.1:8000/docs

---

## Service-Oriented Deployment

The backend is configured to run as a deployable FastAPI service using Uvicorn.

For local development:

uvicorn main:app --reload

For service-oriented execution:

uvicorn main:app --host 0.0.0.0 --port 8000

The application dependencies are defined in requirements.txt, while environment-specific credentials such as the Gemini API key are supplied through environment variables using a .env file.

This configuration allows the backend to be deployed to a compatible cloud or application-hosting environment without changing the core application code.

## Example Chatbot Questions

- How many students are there?
- How many male and female students are there?
- Who is the topper?
- What are the average marks?
- Show all students.
- Show students from Chennai.
- Show students studying MCA.
- Show students from the Computer Science department.
- Show students who scored above 80.
- What are Ananya Sharma's marks?
- Which course is Ananya Sharma studying?

---

## Future Enhancements

Possible future improvements include:

- Authentication and role-based access control
- Partial student updates
- Advanced validation
- Pagination and search
- Frontend user interface
- Deployment to a cloud platform
- Docker containerization
- Vector database integration for unstructured information
- Additional LangGraph tools and conversational memory

---

## Conclusion

The project demonstrates the integration of traditional backend development with Generative AI.

FastAPI provides REST APIs and Swagger documentation, SQLite stores structured student records, SQLAlchemy manages database operations, Gemini interprets natural-language questions and generates responses, and LangGraph coordinates the conversational workflow.

The result is a modular Student Database Management System capable of both conventional CRUD operations and AI-assisted conversational database querying.
