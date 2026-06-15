from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import MaterialsCatalog, LaborCatalog
from ..schemas import (
    MaterialsCatalogCreate, MaterialsCatalogUpdate, MaterialsCatalogResponse,
    LaborCatalogCreate, LaborCatalogUpdate, LaborCatalogResponse
)

router = APIRouter(prefix="/api/catalogs", tags=["Справочники"])


# ========== МАТЕРИАЛЫ ==========

@router.get("/materials", response_model=List[MaterialsCatalogResponse])
def get_materials(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None, description="Фильтр по активности"),
    db: Session = Depends(get_db)
):
    """Получить список материалов из справочника"""
    query = db.query(MaterialsCatalog)
    
    if is_active is not None:
        query = query.filter(MaterialsCatalog.is_active == is_active)
    
    materials = query.offset(skip).limit(limit).all()
    return materials


@router.get("/materials/{material_id}", response_model=MaterialsCatalogResponse)
def get_material(material_id: int, db: Session = Depends(get_db)):
    """Получить материал по ID"""
    material = db.query(MaterialsCatalog).filter(MaterialsCatalog.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="Материал не найден")
    return material


@router.post("/materials", response_model=MaterialsCatalogResponse)
def create_material(material_data: MaterialsCatalogCreate, db: Session = Depends(get_db)):
    """Добавить материал в справочник"""
    db_material = MaterialsCatalog(**material_data.model_dump())
    db.add(db_material)
    db.commit()
    db.refresh(db_material)
    return db_material


@router.put("/materials/{material_id}", response_model=MaterialsCatalogResponse)
def update_material(material_id: int, material_data: MaterialsCatalogUpdate, db: Session = Depends(get_db)):
    """Обновить материал в справочнике"""
    db_material = db.query(MaterialsCatalog).filter(MaterialsCatalog.id == material_id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="Материал не найден")
    
    update_data = material_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_material, field, value)
    
    db.commit()
    db.refresh(db_material)
    return db_material


@router.delete("/materials/{material_id}")
def delete_material(material_id: int, db: Session = Depends(get_db)):
    """Удалить материал из справочника"""
    db_material = db.query(MaterialsCatalog).filter(MaterialsCatalog.id == material_id).first()
    if not db_material:
        raise HTTPException(status_code=404, detail="Материал не найден")
    
    db.delete(db_material)
    db.commit()
    return {"message": "Материал успешно удалён"}


# ========== ТРУДОЗАТРАТЫ ==========

@router.get("/labor", response_model=List[LaborCatalogResponse])
def get_labor_catalog(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    is_active: Optional[bool] = Query(None, description="Фильтр по активности"),
    db: Session = Depends(get_db)
):
    """Получить список трудозатрат из справочника"""
    query = db.query(LaborCatalog)
    
    if is_active is not None:
        query = query.filter(LaborCatalog.is_active == is_active)
    
    labor = query.offset(skip).limit(limit).all()
    return labor


@router.get("/labor/{labor_id}", response_model=LaborCatalogResponse)
def get_labor_item(labor_id: int, db: Session = Depends(get_db)):
    """Получить трудозатрату по ID"""
    labor = db.query(LaborCatalog).filter(LaborCatalog.id == labor_id).first()
    if not labor:
        raise HTTPException(status_code=404, detail="Трудозатрата не найдена")
    return labor


@router.post("/labor", response_model=LaborCatalogResponse)
def create_labor_item(labor_data: LaborCatalogCreate, db: Session = Depends(get_db)):
    """Добавить трудозатрату в справочник"""
    db_labor = LaborCatalog(**labor_data.model_dump())
    db.add(db_labor)
    db.commit()
    db.refresh(db_labor)
    return db_labor


@router.put("/labor/{labor_id}", response_model=LaborCatalogResponse)
def update_labor_item(labor_id: int, labor_data: LaborCatalogUpdate, db: Session = Depends(get_db)):
    """Обновить трудозатрату в справочнике"""
    db_labor = db.query(LaborCatalog).filter(LaborCatalog.id == labor_id).first()
    if not db_labor:
        raise HTTPException(status_code=404, detail="Трудозатрата не найдена")
    
    update_data = labor_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_labor, field, value)
    
    db.commit()
    db.refresh(db_labor)
    return db_labor


@router.delete("/labor/{labor_id}")
def delete_labor_item(labor_id: int, db: Session = Depends(get_db)):
    """Удалить трудозатрату из справочника"""
    db_labor = db.query(LaborCatalog).filter(LaborCatalog.id == labor_id).first()
    if not db_labor:
        raise HTTPException(status_code=404, detail="Трудозатрата не найдена")
    
    db.delete(db_labor)
    db.commit()
    return {"message": "Трудозатрата успешно удалена"}