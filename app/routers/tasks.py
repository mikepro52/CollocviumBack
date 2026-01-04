from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, models, schemas
from ..database import get_db
from ..cache import cache
from ..logger import log
from ..auth import get_current_user
from ..dependencies import rate_limiter_default

router = APIRouter()


@router.get("/", response_model=List[schemas.Task])
@rate_limiter_default
def read_tasks(
        skip: int = 0,
        limit: int = 100,
        status: Optional[str] = None,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Fetching tasks, skip={skip}, limit={limit}, status={status}")

    cache_key = f"tasks_{skip}_{limit}_{status}"
    cached_tasks = cache.get(cache_key)
    if cached_tasks:
        log.debug(f"Tasks served from cache: {cache_key}")
        return cached_tasks

    tasks = crud.get_tasks(db, skip=skip, limit=limit, status=status)
    tasks_dict = [schemas.Task.model_validate(task).model_dump() for task in tasks]
    cache.set(cache_key, tasks_dict, expire=30)

    log.debug(f"Tasks served from database: {len(tasks)} tasks")
    return tasks


@router.post("/", response_model=schemas.Task, status_code=201)
@rate_limiter_default
def create_task(
        task: schemas.TaskCreate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Creating new task: {task.title}")

    db_task = crud.create_task(db=db, task=task)

    cache.delete_pattern("tasks_*")
    log.debug(f"Task created with id: {db_task.id}")

    return db_task


@router.get("/{task_id}", response_model=schemas.Task)
@rate_limiter_default
def read_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Fetching task with id: {task_id}")

    cached_task = cache.get(f"task_{task_id}")
    if cached_task:
        log.debug(f"Task {task_id} served from cache")
        return cached_task

    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        log.warning(f"Task with id {task_id} not found")
        raise HTTPException(status_code=404, detail="Task not found")

    task_dict = schemas.Task.model_validate(db_task).model_dump()
    cache.set(f"task_{task_id}", task_dict, expire=60)

    log.debug(f"Task {task_id} served from database")
    return db_task


@router.put("/{task_id}", response_model=schemas.Task)
@rate_limiter_default
def update_task(
        task_id: int,
        task: schemas.TaskUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Updating task {task_id}")

    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        log.warning(f"Task with id {task_id} not found for update")
        raise HTTPException(status_code=404, detail="Task not found")

    updated_task = crud.update_task(db=db, task_id=task_id, task=task)

    cache.set(f"task_{task_id}", schemas.Task.model_validate(updated_task).model_dump(), expire=60)
    cache.delete_pattern("tasks_*")

    log.debug(f"Task {task_id} updated")
    return updated_task


@router.patch("/{task_id}", response_model=schemas.Task)
@rate_limiter_default
def patch_task(
        task_id: int,
        task: schemas.TaskPatch,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Patching task {task_id}")

    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        log.warning(f"Task with id {task_id} not found for patch")
        raise HTTPException(status_code=404, detail="Task not found")

    updated_task = crud.patch_task(db=db, task_id=task_id, task=task)

    cache.set(f"task_{task_id}", schemas.Task.model_validate(updated_task).model_dump(), expire=60)
    cache.delete_pattern("tasks_*")

    log.debug(f"Task {task_id} patched")
    return updated_task


@router.delete("/{task_id}", status_code=204)
@rate_limiter_default
def delete_task(
        task_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    log.info(f"Deleting task {task_id}")

    db_task = crud.get_task(db, task_id=task_id)
    if db_task is None:
        log.warning(f"Task with id {task_id} not found for deletion")
        raise HTTPException(status_code=404, detail="Task not found")

    crud.delete_task(db=db, task_id=task_id)

    cache.delete(f"task_{task_id}")
    cache.delete_pattern("tasks_*")

    log.debug(f"Task {task_id} deleted")
    return None