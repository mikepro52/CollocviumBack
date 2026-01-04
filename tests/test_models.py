import pytest
from datetime import datetime
from app.models import Task, User
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def test_task_model():
    task = Task(
        title="Test Task",
        description="Test Description",
        status="todo"
    )
    assert task.title == "Test Task"
    assert task.description == "Test Description"
    assert task.status == "todo"
    assert task.id is None
    assert "Task" in repr(task)

def test_user_model():
    user = User(
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        hashed_password="hashedpass",
        disabled=False
    )
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert user.full_name == "Test User"
    assert user.hashed_password == "hashedpass"
    assert user.disabled is False
    assert user.id is None
    assert "User" in repr(user)

def test_task_model_defaults():
    task = Task(title="Test")
    assert task.status == "todo"
    assert task.description is None

def test_user_model_defaults():
    user = User(username="user", hashed_password="pass")
    assert user.disabled is False
    assert user.email is None
    assert user.full_name is None

def test_task_dates(db_session):
    task = Task(title="Test Task")
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)
    assert task.created_at is not None
    assert isinstance(task.created_at, datetime)
    assert task.updated_at is None

def test_user_dates(db_session):
    user = User(username="testuser", hashed_password="pass")
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    assert user.created_at is not None
    assert isinstance(user.created_at, datetime)