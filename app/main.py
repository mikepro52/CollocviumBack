from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
import enum

# Импортируем наши модули
from app.database import engine, Base, get_db
from app import models, schemas
import app.crud as crud

# Создаем таблицы в базе данных
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="To-Do List API",
    description="REST API для управления списком задач с SQLite базой данных",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# ============ ЭНДПОИНТЫ ============

@app.get("/", tags=["Информация"])
def read_root():
    """Корневой эндпоинт с информацией об API"""
    return {
        "message": "Добро пожаловать в To-Do List API!",
        "description": "REST API для управления списком задач с SQLite БД",
        "database": "SQLite (todo.db)",
        "endpoints": {
            "docs": "/docs",
            "redoc": "/redoc",
            "health": "/health",
            "all_tasks": "/tasks",
            "create_task": "POST /tasks",
            "get_task": "/tasks/{id}",
            "update_task": "PUT /tasks/{id}",
            "patch_task": "PATCH /tasks/{id}",
            "delete_task": "DELETE /tasks/{id}"
        }
    }


@app.get("/health", tags=["Информация"])
def health_check():
    """Проверка работоспособности API"""
    return {
        "status": "ok",
        "service": "To-Do List API",
        "version": "1.0.0",
        "database": "SQLite"
    }


# ============ CRUD ОПЕРАЦИИ ============

@app.get("/tasks", response_model=List[schemas.TaskResponse], tags=["Задачи"])
def read_tasks(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db)
):
    """
    Получить список всех задач.

    - **skip**: количество записей для пропуска (пагинация)
    - **limit**: максимальное количество возвращаемых записей
    """
    tasks = crud.get_tasks(db, skip=skip, limit=limit)
    return tasks


@app.post("/tasks",
          response_model=schemas.TaskResponse,
          status_code=status.HTTP_201_CREATED,
          tags=["Задачи"])
def create_task(
        task: schemas.TaskCreate,
        db: Session = Depends(get_db)
):
    """
    Создать новую задачу.

    Пример тела запроса:
    ```json
    {
        "title": "Купить молоко",
        "description": "Обязательно 3.2% жирности",
        "status": "todo"
    }
    ```
    """
    return crud.create_task(db, task)


@app.get("/tasks/{task_id}",
         response_model=schemas.TaskResponse,
         tags=["Задачи"])
def read_task(
        task_id: int,
        db: Session = Depends(get_db)
):
    """
    Получить одну задачу по ID.

    - **task_id**: ID задачи (целое число)
    """
    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return db_task


@app.put("/tasks/{task_id}",
         response_model=schemas.TaskResponse,
         tags=["Задачи"])
def update_task_full(
        task_id: int,
        task_update: schemas.TaskCreate,
        db: Session = Depends(get_db)
):
    """
    Полностью обновить задачу по ID (все поля).

    - **task_id**: ID задачи для обновления
    """
    db_task = crud.update_task(db, task_id, task_update)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return db_task


@app.patch("/tasks/{task_id}",
           response_model=schemas.TaskResponse,
           tags=["Задачи"])
def update_task_partial(
        task_id: int,
        task_update: schemas.TaskUpdate,  # ← ЭТОГО ПАРАМЕТРА НЕТ!
        db: Session = Depends(get_db)
):
    """
    Частично обновить задачу по ID (только указанные поля).

    Пример тела запроса (обновить только статус):
    ```json
    {
        "status": "done"
    }
    ```
    """
    db_task = crud.update_task(db, task_id, task_update)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return db_task

@app.delete("/tasks/{task_id}",
            status_code=status.HTTP_204_NO_CONTENT,
            tags=["Задачи"])
def delete_task(
        task_id: int,
        db: Session = Depends(get_db)
):
    """
    Удалить задачу по ID.

    - **task_id**: ID задачи для удаления

    Возвращает статус 204 No Content при успешном удалении.
    """
    db_task = crud.delete_task(db, task_id)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return None


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)