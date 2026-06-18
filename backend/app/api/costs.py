from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from ..database import get_db
from ..models import (
    Object, ObjectMaterial, ObjectLabor, 
    WorkSection, WorkSubsection
)
from ..schemas import (
    SubsectionCostResponse, SectionCostResponse, 
    ObjectTotalCostResponse
)
from decimal import Decimal

router = APIRouter(prefix="/api/costs", tags=["Расчёты стоимости"])


@router.get("/object/{object_id}/subsection/{subsection_id}", 
            response_model=SubsectionCostResponse)
def get_subsection_costs(
    object_id: int,
    subsection_id: int,
    db: Session = Depends(get_db)
):
    """Расчёт стоимости конкретного подраздела"""
    
    # Проверяем существование объекта
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Получаем название подраздела
    subsection = db.query(WorkSubsection).filter(
        WorkSubsection.id == subsection_id
    ).first()
    if not subsection:
        raise HTTPException(status_code=404, detail="Подраздел не найден")
    
    # Считаем материалы (quantity * unit_price)
    materials_total = db.query(
        func.coalesce(func.sum(ObjectMaterial.quantity * ObjectMaterial.unit_price), 0)
    ).filter(
        ObjectMaterial.object_id == object_id,
        ObjectMaterial.subsection_id == subsection_id
    ).scalar()
    
    # Считаем трудозатраты (hours * hourly_rate)
    labor_total = db.query(
        func.coalesce(func.sum(ObjectLabor.hours * ObjectLabor.hourly_rate), 0)
    ).filter(
        ObjectLabor.object_id == object_id,
        ObjectLabor.subsection_id == subsection_id
    ).scalar()
    
    return SubsectionCostResponse(
        subsection_id=subsection_id,
        subsection_name=subsection.name,
        materials_total=materials_total,
        labor_total=labor_total,
        total=materials_total + labor_total
    )


@router.get("/object/{object_id}/section/{section_id}", 
            response_model=SectionCostResponse)
def get_section_costs(
    object_id: int,
    section_id: int,
    db: Session = Depends(get_db)
):
    """Расчёт стоимости всего раздела со всеми подразделами"""
    
    # Проверяем существование объекта
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Получаем раздел
    section = db.query(WorkSection).filter(
        WorkSection.id == section_id
    ).first()
    if not section:
        raise HTTPException(status_code=404, detail="Раздел не найден")
    
    # Получаем все подразделы этого раздела
    subsections = db.query(WorkSubsection).filter(
        WorkSubsection.section_id == section_id
    ).order_by(WorkSubsection.display_order).all()
    
    section_materials = Decimal('0')
    section_labor = Decimal('0')
    subsection_costs = []
    
    for subsection in subsections:
        # Материалы подраздела
        materials = db.query(
            func.coalesce(func.sum(ObjectMaterial.quantity * ObjectMaterial.unit_price), 0)
        ).filter(
            ObjectMaterial.object_id == object_id,
            ObjectMaterial.subsection_id == subsection.id
        ).scalar()
        
        # Трудозатраты подраздела
        labor = db.query(
            func.coalesce(func.sum(ObjectLabor.hours * ObjectLabor.hourly_rate), 0)
        ).filter(
            ObjectLabor.object_id == object_id,
            ObjectLabor.subsection_id == subsection.id
        ).scalar()
        
        subsection_costs.append(SubsectionCostResponse(
            subsection_id=subsection.id,
            subsection_name=subsection.name,
            materials_total=materials,
            labor_total=labor,
            total=materials + labor
        ))
        
        section_materials += materials
        section_labor += labor
    
    return SectionCostResponse(
        section_id=section_id,
        section_name=section.name,
        subsections=subsection_costs,
        section_materials_total=section_materials,
        section_labor_total=section_labor,
        section_grand_total=section_materials + section_labor
    )


@router.get("/object/{object_id}/total", 
            response_model=ObjectTotalCostResponse)
def get_object_total(object_id: int, db: Session = Depends(get_db)):
    """Общая стоимость объекта"""
    
    # Проверяем существование объекта
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Считаем все материалы объекта (quantity * unit_price)
    total_materials = db.query(
        func.coalesce(func.sum(ObjectMaterial.quantity * ObjectMaterial.unit_price), 0)
    ).filter(
        ObjectMaterial.object_id == object_id
    ).scalar()
    
    # Считаем все трудозатраты объекта (hours * hourly_rate)
    total_labor = db.query(
        func.coalesce(func.sum(ObjectLabor.hours * ObjectLabor.hourly_rate), 0)
    ).filter(
        ObjectLabor.object_id == object_id
    ).scalar()
    
    return ObjectTotalCostResponse(
        object_id=object_id,
        total_materials=total_materials,
        total_labor=total_labor,
        grand_total=total_materials + total_labor
    )