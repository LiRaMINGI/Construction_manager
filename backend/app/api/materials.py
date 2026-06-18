from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from ..database import get_db
from ..models import ObjectMaterial, Object, WorkSubsection  # ← УБРАЛ Material

router = APIRouter(prefix="/api/materials", tags=["Материалы"])


# === Pydantic схемы ===

class MaterialCreate(BaseModel):
    object_id: int
    subsection_id: int
    material_id: Optional[int] = None  # ID справочного материала (если есть)
    custom_name: Optional[str] = None  # Кастомное название (если нет в справочнике)
    quantity: float
    unit_price: float


class MaterialUpdate(BaseModel):
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    custom_name: Optional[str] = None


class MaterialResponse(BaseModel):
    id: int
    object_id: int
    subsection_id: int
    material_id: Optional[int]
    custom_name: Optional[str]
    quantity: float
    unit_price: float
    total: float
    
    class Config:
        from_attributes = True


# === Эндпоинты ===

@router.get("/object/{object_id}", response_model=List[MaterialResponse])
def get_object_materials(object_id: int, db: Session = Depends(get_db)):
    """Получить все материалы объекта"""
    materials = db.query(ObjectMaterial).filter(
        ObjectMaterial.object_id == object_id
    ).all()
    
    result = []
    for m in materials:
        total = float(m.quantity * m.unit_price)
        result.append({
            "id": m.id,
            "object_id": m.object_id,
            "subsection_id": m.subsection_id,
            "material_id": m.material_id,
            "custom_name": m.custom_name,
            "quantity": float(m.quantity),
            "unit_price": float(m.unit_price),
            "total": total
        })
    
    return result


@router.post("/", response_model=MaterialResponse)
def create_material(data: MaterialCreate, db: Session = Depends(get_db)):
    """Добавить материал к объекту"""
    # Проверяем существование объекта
    obj = db.query(Object).filter(Object.id == data.object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Проверяем существование подраздела
    subsection = db.query(WorkSubsection).filter(
        WorkSubsection.id == data.subsection_id
    ).first()
    if not subsection:
        raise HTTPException(status_code=404, detail="Подраздел не найден")
    
    # Создаём материал
    material = ObjectMaterial(
        object_id=data.object_id,
        subsection_id=data.subsection_id,
        material_id=data.material_id,
        custom_name=data.custom_name,
        quantity=data.quantity,
        unit_price=data.unit_price
    )
    
    db.add(material)
    db.commit()
    db.refresh(material)
    
    total = float(material.quantity * material.unit_price)
    
    return {
        "id": material.id,
        "object_id": material.object_id,
        "subsection_id": material.subsection_id,
        "material_id": material.material_id,
        "custom_name": material.custom_name,
        "quantity": float(material.quantity),
        "unit_price": float(material.unit_price),
        "total": total
    }


@router.put("/{material_id}", response_model=MaterialResponse)
def update_material(material_id: int, data: MaterialUpdate, db: Session = Depends(get_db)):
    """Обновить материал"""
    material = db.query(ObjectMaterial).filter(
        ObjectMaterial.id == material_id
    ).first()
    
    if not material:
        raise HTTPException(status_code=404, detail="Материал не найден")
    
    # Обновляем только переданные поля
    if data.quantity is not None:
        material.quantity = data.quantity
    if data.unit_price is not None:
        material.unit_price = data.unit_price
    if data.custom_name is not None:
        material.custom_name = data.custom_name
    
    db.commit()
    db.refresh(material)
    
    total = float(material.quantity * material.unit_price)
    
    return {
        "id": material.id,
        "object_id": material.object_id,
        "subsection_id": material.subsection_id,
        "material_id": material.material_id,
        "custom_name": material.custom_name,
        "quantity": float(material.quantity),
        "unit_price": float(material.unit_price),
        "total": total
    }


@router.delete("/{material_id}")
def delete_material(material_id: int, db: Session = Depends(get_db)):
    """Удалить материал"""
    material = db.query(ObjectMaterial).filter(
        ObjectMaterial.id == material_id
    ).first()
    
    if not material:
        raise HTTPException(status_code=404, detail="Материал не найден")
    
    db.delete(material)
    db.commit()
    
    return {"message": "Материал удалён"}