
from pydantic import BaseModel, Field, ConfigDict


class QuizResponse(BaseModel):
    id: int
    title: str
    description: str | None

    model_config = ConfigDict(from_attributes=True)


class QuestionResponse(BaseModel):
    id: int
    text: str
    options: list[str]


class AnswerItem(BaseModel):
    question_id: int
    selected_option: int = Field(ge=0)


class SubmitAnswers(BaseModel):
    answers: list[AnswerItem]


class QuizResult(BaseModel):
    attempt_id: int
    quiz_id: int
    score: int
    total: int
    percentage: float
