from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import Object
from ..schemas import ObjectCreate, ObjectUpdate, ObjectResponse

router = APIRouter(prefix="/api/objects", tags=["Объекты"])


@router.get("/", response_model=List[ObjectResponse])
def get_objects(
    skip: int = Query(0, ge=0, description="Пропустить N объектов"),
    limit: int = Query(100, ge=1, le=1000, description="Максимум объектов"),
    status: Optional[str] = Query(None, description="Фильтр по статусу"),
    db: Session = Depends(get_db)
):
    """Получить список всех объектов с пагинацией"""
    query = db.query(Object)
    
    if status:
        query = query.filter(Object.status == status)
    
    objects = query.offset(skip).limit(limit).all()
    return objects


@router.get("/{object_id}", response_model=ObjectResponse)
def get_object(object_id: int, db: Session = Depends(get_db)):
    """Получить объект по ID"""
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    return obj


@router.post("/", response_model=ObjectResponse)
def create_object(obj_data: ObjectCreate, db: Session = Depends(get_db)):
    """Создать новый объект"""
    db_object = Object(**obj_data.model_dump())
    db.add(db_object)
    db.commit()
    db.refresh(db_object)
    return db_object


@router.put("/{object_id}", response_model=ObjectResponse)
def update_object(object_id: int, obj_data: ObjectUpdate, db: Session = Depends(get_db)):
    """Обновить объект"""
    db_object = db.query(Object).filter(Object.id == object_id).first()
    if not db_object:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Обновляем только те поля, которые переданы
    update_data = obj_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_object, field, value)
    
    db.commit()
    db.refresh(db_object)
    return db_object


@router.delete("/{object_id}")
def delete_object(object_id: int, db: Session = Depends(get_db)):
    """Удалить объект"""
    db_object = db.query(Object).filter(Object.id == object_id).first()
    if not db_object:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    db.delete(db_object)
    db.commit()
    return {"message": "Объект успешно удалён"}