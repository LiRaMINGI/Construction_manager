from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Worker
from ..schemas import WorkerCreate, WorkerUpdate, WorkerResponse

router = APIRouter(prefix="/api/workers", tags=["Работники"])


@router.get("/", response_model=List[WorkerResponse])
def get_workers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None, description="Фильтр по активности"),
    db: Session = Depends(get_db)
):
    """Получить список работников"""
    query = db.query(Worker)
    
    if is_active is not None:
        query = query.filter(Worker.is_active == is_active)
    
    workers = query.offset(skip).limit(limit).all()
    return workers


@router.get("/{worker_id}", response_model=WorkerResponse)
def get_worker(worker_id: int, db: Session = Depends(get_db)):
    """Получить работника по ID"""
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=404, detail="Работник не найден")
    return worker


@router.post("/", response_model=WorkerResponse)
def create_worker(worker_data: WorkerCreate, db: Session = Depends(get_db)):
    """Создать нового работника"""
    db_worker = Worker(**worker_data.model_dump())
    db.add(db_worker)
    db.commit()
    db.refresh(db_worker)
    return db_worker


@router.put("/{worker_id}", response_model=WorkerResponse)
def update_worker(worker_id: int, worker_data: WorkerUpdate, db: Session = Depends(get_db)):
    """Обновить работника"""
    db_worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not db_worker:
        raise HTTPException(status_code=404, detail="Работник не найден")
    
    update_data = worker_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_worker, field, value)
    
    db.commit()
    db.refresh(db_worker)
    return db_worker


@router.delete("/{worker_id}")
def delete_worker(worker_id: int, db: Session = Depends(get_db)):
    """Удалить работника"""
    db_worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not db_worker:
        raise HTTPException(status_code=404, detail="Работник не найден")
    
    db.delete(db_worker)
    db.commit()
    return {"message": "Работник успешно удалён"}