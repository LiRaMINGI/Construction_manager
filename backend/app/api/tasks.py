from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from ..database import get_db
from ..models import Task, TaskWorker, Worker
from ..schemas import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter(prefix="/api/tasks", tags=["Задачи"])


@router.get("/", response_model=List[TaskResponse])
def get_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    object_id: Optional[int] = Query(None, description="Фильтр по объекту"),
    status: Optional[str] = Query(None, description="Фильтр по статусу"),
    db: Session = Depends(get_db)
):
    """Получить список задач с фильтрами"""
    query = db.query(Task)
    
    if object_id:
        query = query.filter(Task.object_id == object_id)
    if status:
        query = query.filter(Task.status == status)
    
    tasks = query.offset(skip).limit(limit).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Получить задачу по ID"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@router.post("/", response_model=TaskResponse)
def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
    """Создать новую задачу"""
    db_task = Task(**task_data.model_dump())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, db: Session = Depends(get_db)):
    """Обновить задачу"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)
    
    db.commit()
    db.refresh(db_task)
    return db_task


@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Удалить задачу"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Задача успешно удалена"}


@router.post("/{task_id}/workers/{worker_id}")
def assign_worker_to_task(
    task_id: int,
    worker_id: int,
    role: str = Query("исполнитель", description="Роль: бригадир или исполнитель"),
    hours_planned: float = Query(0, ge=0, description="Запланированные часы"),
    db: Session = Depends(get_db)
):
    """Назначить рабочего на задачу"""
    # Проверяем существование задачи
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    # Проверяем существование рабочего
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Рабочий не найден")
    
    # Проверяем, не назначен ли уже
    existing = db.query(TaskWorker).filter(
        TaskWorker.task_id == task_id,
        TaskWorker.worker_id == worker_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Рабочий уже назначен на эту задачу")
    
    # Создаём назначение
    assignment = TaskWorker(
        task_id=task_id,
        worker_id=worker_id,
        role=role,
        hours_planned=hours_planned
    )
    db.add(assignment)
    db.commit()
    
    return {"message": "Рабочий успешно назначен на задачу"}


@router.get("/{task_id}/workers")
def get_task_workers(task_id: int, db: Session = Depends(get_db)):
    """Получить список рабочих, назначенных на задачу"""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    workers = db.query(TaskWorker).filter(TaskWorker.task_id == task_id).all()
    return workers