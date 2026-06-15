from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Position
from ..schemas import PositionCreate, PositionUpdate, PositionResponse

router = APIRouter(prefix="/api/positions", tags=["Должности"])


@router.get("/", response_model=List[PositionResponse])
def get_positions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Получить список должностей"""
    positions = db.query(Position).offset(skip).limit(limit).all()
    return positions


@router.get("/{position_id}", response_model=PositionResponse)
def get_position(position_id: int, db: Session = Depends(get_db)):
    """Получить должность по ID"""
    position = db.query(Position).filter(Position.id == position_id).first()
    if not position:
        raise HTTPException(status_code=404, detail="Должность не найдена")
    return position


@router.post("/", response_model=PositionResponse)
def create_position(position_data: PositionCreate, db: Session = Depends(get_db)):
    """Создать новую должность"""
    db_position = Position(**position_data.model_dump())
    db.add(db_position)
    db.commit()
    db.refresh(db_position)
    return db_position


@router.put("/{position_id}", response_model=PositionResponse)
def update_position(position_id: int, position_data: PositionUpdate, db: Session = Depends(get_db)):
    """Обновить должность"""
    db_position = db.query(Position).filter(Position.id == position_id).first()
    if not db_position:
        raise HTTPException(status_code=404, detail="Должность не найдена")
    
    update_data = position_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_position, field, value)
    
    db.commit()
    db.refresh(db_position)
    return db_position


@router.delete("/{position_id}")
def delete_position(position_id: int, db: Session = Depends(get_db)):
    """Удалить должность"""
    db_position = db.query(Position).filter(Position.id == position_id).first()
    if not db_position:
        raise HTTPException(status_code=404, detail="Должность не найдена")
    
    db.delete(db_position)
    db.commit()
    return {"message": "Должность успешно удалена"}