from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from ..database import get_db
from ..models import ObjectLabor, Object, WorkSubsection

router = APIRouter(prefix="/api/labor", tags=["Трудозатраты"])


# === Pydantic схемы ===

class LaborCreate(BaseModel):
    object_id: int
    subsection_id: int
    labor_id: Optional[int] = None
    custom_name: Optional[str] = None
    hours: float
    hourly_rate: float
    unit: Optional[str] = None  # ← ДОБАВИТЬ


class LaborUpdate(BaseModel):
    hours: Optional[float] = None
    hourly_rate: Optional[float] = None
    custom_name: Optional[str] = None
    unit: Optional[str] = None  # ← ДОБАВИТЬ


class LaborResponse(BaseModel):
    id: int
    object_id: int
    subsection_id: int
    labor_id: Optional[int]
    custom_name: Optional[str]
    hours: float
    hourly_rate: float
    unit: Optional[str]  # ← ДОБАВИТЬ
    total: float
    
    class Config:
        from_attributes = True


# === Эндпоинты ===

@router.get("/object/{object_id}", response_model=List[LaborResponse])
def get_object_labor(object_id: int, db: Session = Depends(get_db)):
    """Получить все трудозатраты объекта"""
    labor_items = db.query(ObjectLabor).filter(
        ObjectLabor.object_id == object_id
    ).all()
    
    result = []
    for l in labor_items:
        total = float(l.hours * l.hourly_rate)
        result.append({
            "id": l.id,
            "object_id": l.object_id,
            "subsection_id": l.subsection_id,
            "labor_id": l.labor_id,
            "custom_name": l.custom_name,
            "hours": float(l.hours),
            "hourly_rate": float(l.hourly_rate),
            "unit": l.unit or "",  # ← ДОБАВИТЬ
            "total": total
        })
    
    return result


@router.post("/", response_model=LaborResponse)
def create_labor(data: LaborCreate, db: Session = Depends(get_db)):
    """Добавить трудозатраты к объекту"""
    obj = db.query(Object).filter(Object.id == data.object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    subsection = db.query(WorkSubsection).filter(
        WorkSubsection.id == data.subsection_id
    ).first()
    if not subsection:
        raise HTTPException(status_code=404, detail="Подраздел не найден")
    
    labor = ObjectLabor(
        object_id=data.object_id,
        subsection_id=data.subsection_id,
        labor_id=data.labor_id,
        custom_name=data.custom_name,
        hours=data.hours,
        hourly_rate=data.hourly_rate,
        unit=data.unit  # ← ДОБАВИТЬ
    )
    
    db.add(labor)
    db.commit()
    db.refresh(labor)
    
    total = float(labor.hours * labor.hourly_rate)
    
    return {
        "id": labor.id,
        "object_id": labor.object_id,
        "subsection_id": labor.subsection_id,
        "labor_id": labor.labor_id,
        "custom_name": labor.custom_name,
        "hours": float(labor.hours),
        "hourly_rate": float(labor.hourly_rate),
        "unit": labor.unit or "",  # ← ДОБАВИТЬ
        "total": total
    }


@router.put("/{labor_id}", response_model=LaborResponse)
def update_labor(labor_id: int, data: LaborUpdate, db: Session = Depends(get_db)):
    """Обновить трудозатраты"""
    labor = db.query(ObjectLabor).filter(
        ObjectLabor.id == labor_id
    ).first()
    
    if not labor:
        raise HTTPException(status_code=404, detail="Трудозатраты не найдены")
    
    if data.hours is not None:
        labor.hours = data.hours
    if data.hourly_rate is not None:
        labor.hourly_rate = data.hourly_rate
    if data.custom_name is not None:
        labor.custom_name = data.custom_name
    if data.unit is not None:  # ← ДОБАВИТЬ
        labor.unit = data.unit
    
    db.commit()
    db.refresh(labor)
    
    total = float(labor.hours * labor.hourly_rate)
    
    return {
        "id": labor.id,
        "object_id": labor.object_id,
        "subsection_id": labor.subsection_id,
        "labor_id": labor.labor_id,
        "custom_name": labor.custom_name,
        "hours": float(labor.hours),
        "hourly_rate": float(labor.hourly_rate),
        "unit": labor.unit or "",  # ← ДОБАВИТЬ
        "total": total
    }


@router.delete("/{labor_id}")
def delete_labor(labor_id: int, db: Session = Depends(get_db)):
    """Удалить трудозатраты"""
    labor = db.query(ObjectLabor).filter(
        ObjectLabor.id == labor_id
    ).first()
    
    if not labor:
        raise HTTPException(status_code=404, detail="Трудозатраты не найдены")
    
    db.delete(labor)
    db.commit()
    
    return {"message": "Трудозатраты удалены"}