
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db, SessionLocal
from app.models import Quiz, Question, QuizAttempt
from app.schemas import (
    QuizResponse,
    QuestionResponse,
    SubmitAnswers,
    QuizResult
)


def seed_data(db: Session):
    """Добавляет демонстрационную викторину при первом запуске."""

    if db.query(Quiz).first():
        return

    quiz = Quiz(
        title="Основы DevOps",
        description="Проверьте знания Docker, Git и CI/CD."
    )

    quiz.questions = [
        Question(
            text="Что такое Docker?",
            options=[
                "Язык программирования",
                "Платформа контейнеризации",
                "Система управления базами данных",
                "Операционная система"
            ],
            correct_option=1
        ),
        Question(
            text="Для чего используется Git?",
            options=[
                "Для управления версиями кода",
                "Для создания баз данных",
                "Для запуска контейнеров",
                "Для настройки серверов"
            ],
            correct_option=0
        ),
        Question(
            text="Что означает CI?",
            options=[
                "Continuous Integration",
                "Computer Interface",
                "Central Installation",
                "Code Internet"
            ],
            correct_option=0
        ),
        Question(
            text="Что такое Docker-образ?",
            options=[
                "Запущенный контейнер",
                "Шаблон для создания контейнера",
                "Текстовый файл",
                "Сетевой протокол"
            ],
            correct_option=1
        ),
        Question(
            text="Для чего используется GitHub Actions?",
            options=[
                "Для автоматизации процессов разработки",
                "Для хранения паролей",
                "Для создания HTML-страниц",
                "Для управления базами данных"
            ],
            correct_option=0
        )
    ]

    db.add(quiz)
    db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

    yield


app = FastAPI(
    title="Quiz Constructor API",
    description="REST API для конструктора и прохождения викторин.",
    version="1.0.0",
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Quiz server is running"}


@app.get("/api/quizzes", response_model=list[QuizResponse])
def get_quizzes(db: Session = Depends(get_db)):
    return db.query(Quiz).all()


@app.get(
    "/api/quizzes/{quiz_id}/questions",
    response_model=list[QuestionResponse]
)
def get_questions(
    quiz_id: int,
    db: Session = Depends(get_db)
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    return quiz.questions


@app.post(
    "/api/quizzes/{quiz_id}/submit",
    response_model=QuizResult
)
def submit_answers(
    quiz_id: int,
    submission: SubmitAnswers,
    db: Session = Depends(get_db)
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()

    if not quiz:
        raise HTTPException(
            status_code=404,
            detail="Quiz not found"
        )

    questions = quiz.questions

    if not questions:
        raise HTTPException(
            status_code=400,
            detail="Quiz has no questions"
        )

    answers = submission.answers
    submitted_ids = [answer.question_id for answer in answers]
    expected_ids = {question.id for question in questions}

    if len(submitted_ids) != len(set(submitted_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate answers are not allowed"
        )

    if set(submitted_ids) != expected_ids:
        raise HTTPException(
            status_code=400,
            detail="You must answer every question exactly once"
        )

    answers_by_id = {
        answer.question_id: answer.selected_option
        for answer in answers
    }

    score = 0

    for question in questions:
        selected = answers_by_id[question.id]

        if selected < 0 or selected >= len(question.options):
            raise HTTPException(
                status_code=400,
                detail=f"Invalid option for question {question.id}"
            )

        if selected == question.correct_option:
            score += 1

    total = len(questions)
    percentage = round(score / total * 100, 2)

    attempt = QuizAttempt(
        quiz_id=quiz_id,
        score=score,
        total=total
    )

    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return QuizResult(
        attempt_id=attempt.id,
        quiz_id=quiz_id,
        score=score,
        total=total,
        percentage=percentage
    )


@app.get("/api/attempts/{attempt_id}", response_model=QuizResult)
def get_attempt(
    attempt_id: int,
    db: Session = Depends(get_db)
):
    attempt = (
        db.query(QuizAttempt)
        .filter(QuizAttempt.id == attempt_id)
        .first()
    )

    if not attempt:
        raise HTTPException(
            status_code=404,
            detail="Attempt not found"
        )

    return QuizResult(
        attempt_id=attempt.id,
        quiz_id=attempt.quiz_id,
        score=attempt.score,
        total=attempt.total,
        percentage=round(attempt.score / attempt.total * 100, 2)
    )
