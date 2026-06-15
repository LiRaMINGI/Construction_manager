from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import ObjectMaterial, ObjectLabor
from ..schemas import (
    ObjectMaterialCreate, ObjectMaterialResponse,
    ObjectLaborCreate, ObjectLaborResponse
)

router = APIRouter(prefix="/api/estimates", tags=["Сметы и Затраты"])


# ========== МАТЕРИАЛЫ ==========

@router.post("/materials", response_model=ObjectMaterialResponse)
def add_material_to_object(material_data: ObjectMaterialCreate, db: Session = Depends(get_db)):
    """Добавить материал к подразделу объекта"""
    # Создаём объект, но НЕ передаём total_price (база посчитает сама)
    db_material = ObjectMaterial(
        object_id=material_data.object_id,
        subsection_id=material_data.subsection_id,
        material_id=material_data.material_id,
        quantity=material_data.quantity,
        unit_price=material_data.unit_price,
        is_custom=material_data.is_custom,
        custom_name=material_data.custom_name
    )
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    return db_material


@router.get("/materials/object/{object_id}", response_model=List[ObjectMaterialResponse])
def get_object_materials(object_id: int, db: Session = Depends(get_db)):
    """Получить все материалы конкретного объекта"""
    return db.query(ObjectMaterial).filter(ObjectMaterial.object_id == object_id).all()


# ========== ТРУДОЗАТРАТЫ ==========

@router.post("/labor", response_model=ObjectLaborResponse)
def add_labor_to_object(labor_data: ObjectLaborCreate, db: Session = Depends(get_db)):
    """Добавить трудозатраты к подразделу объекта"""
    # Создаём объект, но НЕ передаём total_cost (база посчитает сама)
    db_labor = ObjectLabor(
        object_id=labor_data.object_id,
        subsection_id=labor_data.subsection_id,
        labor_id=labor_data.labor_id,
        hours=labor_data.hours,
        hourly_rate=labor_data.hourly_rate,
        is_custom=labor_data.is_custom,
        custom_name=labor_data.custom_name
    )
    db.add(db_labor)
    db.commit()
    db.refresh(db_labor)
    return db_labor


@router.get("/labor/object/{object_id}", response_model=List[ObjectLaborResponse])
def get_object_labor(object_id: int, db: Session = Depends(get_db)):
    """Получить все трудозатраты конкретного объекта"""
    return db.query(ObjectLabor).filter(ObjectLabor.object_id == object_id).all()