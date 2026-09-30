from pydantic import BaseModel, ConfigDict


class StudentBase(BaseModel):
    name: str
    age: int
    gender: str
    email: str
    course: str
    department: str
    year: int
    marks: float
    city: str


class StudentCreate(StudentBase):
    pass


class StudentUpdate(StudentBase):
    pass


class StudentResponse(StudentBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str