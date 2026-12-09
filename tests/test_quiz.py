
import os

# Для тестирования используем отдельную SQLite-базу.
os.environ["DATABASE_URL"] = "sqlite:///./test_quiz.db"

import pytest

from fastapi.testclient import TestClient

from app.main import app, seed_data
from app.database import Base, engine, SessionLocal


@pytest.fixture
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()

    with TestClient(app) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)


def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_get_quizzes(client):
    response = client.get("/api/quizzes")

    assert response.status_code == 200
    assert len(response.json()) >= 1
    assert response.json()[0]["title"] == "Основы DevOps"


def test_get_questions(client):
    response = client.get("/api/quizzes/1/questions")

    assert response.status_code == 200
    assert len(response.json()) == 5

    # Правильные ответы не должны раскрываться.
    assert "correct_option" not in response.json()[0]


def test_submit_correct_answers(client):
    questions = client.get("/api/quizzes/1/questions").json()

    answers = [
        {"question_id": question["id"], "selected_option": correct}
        for question, correct in zip(
            questions,
            [1, 0, 0, 1, 0]
        )
    ]

    response = client.post(
        "/api/quizzes/1/submit",
        json={"answers": answers}
    )

    assert response.status_code == 200
    assert response.json()["score"] == 5
    assert response.json()["total"] == 5
    assert response.json()["percentage"] == 100.0


def test_submit_incorrect_answers(client):
    questions = client.get("/api/quizzes/1/questions").json()

    answers = [
        {"question_id": question["id"], "selected_option": 0}
        for question in questions
    ]

    response = client.post(
        "/api/quizzes/1/submit",
        json={"answers": answers}
    )

    assert response.status_code == 200
    assert response.json()["score"] == 3



def test_submit_incomplete_answers(client):
    questions = client.get("/api/quizzes/1/questions").json()

    response = client.post(
        "/api/quizzes/1/submit",
        json={
            "answers": [
                {
                    "question_id": questions[0]["id"],
                    "selected_option": 1
                }
            ]
        }
    )

    assert response.status_code == 400


def test_submit_duplicate_answers(client):
    response = client.post(
        "/api/quizzes/1/submit",
        json={
            "answers": [
                {"question_id": 1, "selected_option": 1},
                {"question_id": 1, "selected_option": 1},
                {"question_id": 2, "selected_option": 0},
                {"question_id": 3, "selected_option": 0},
                {"question_id": 4, "selected_option": 1},
                {"question_id": 5, "selected_option": 0}
            ]
        }
    )

    assert response.status_code == 400


def test_invalid_quiz(client):
    response = client.get("/api/quizzes/999/questions")

    assert response.status_code == 404


def test_invalid_option(client):
    questions = client.get("/api/quizzes/1/questions").json()

    answers = [
        {"question_id": question["id"], "selected_option": 0}
        for question in questions
    ]

    answers[0]["selected_option"] = 100

    response = client.post(
        "/api/quizzes/1/submit",
        json={"answers": answers}
    )

    assert response.status_code == 400


def test_get_saved_attempt(client):
    questions = client.get("/api/quizzes/1/questions").json()

    answers = [
        {"question_id": question["id"], "selected_option": 1}
        for question in questions
    ]

    submit_response = client.post(
        "/api/quizzes/1/submit",
        json={"answers": answers}
    )

    attempt_id = submit_response.json()["attempt_id"]

    response = client.get(f"/api/attempts/{attempt_id}")

    assert response.status_code == 200
    assert response.json()["attempt_id"] == attempt_id


def test_invalid_attempt(client):
    response = client.get("/api/attempts/999")

    assert response.status_code == 404
