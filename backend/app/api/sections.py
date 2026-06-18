from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from ..database import get_db
from ..models import (
    WorkSection, WorkSubsection, ObjectMaterial, ObjectLabor, Task
)
from sqlalchemy import func

router = APIRouter(prefix="/api/sections", tags=["Разделы и подразделы работ"])


@router.get("/object/{object_id}/structure")
def get_object_structure(object_id: int, db: Session = Depends(get_db)):
    """Полная структура объекта: разделы → подразделы → материалы/трудозатраты"""
    
    # Проверяем существование объекта
    from ..models import Object
    obj = db.query(Object).filter(Object.id == object_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Объект не найден")
    
    # Получаем все разделы
    sections = db.query(WorkSection).order_by(WorkSection.display_order).all()
    
    result = []
    
    for section in sections:
        section_data = {
            "id": section.id,
            "name": section.name,
            "description": section.description,
            "subsections": []
        }
        
        # Получаем подразделы этого раздела
        subsections = db.query(WorkSubsection).filter(
            WorkSubsection.section_id == section.id
        ).order_by(WorkSubsection.display_order).all()
        
        for subsection in subsections:
            # Материалы подраздела
            materials = db.query(ObjectMaterial).filter(
                ObjectMaterial.object_id == object_id,
                ObjectMaterial.subsection_id == subsection.id
            ).all()
            
            materials_list = []
            for m in materials:
                material_name = m.custom_name or (m.material.name if m.material else "Неизвестно")
                unit = m.material.unit if m.material else "шт"
                materials_list.append({
                    "id": m.id,
                    "name": material_name,
                    "quantity": float(m.quantity),
                    "unit": unit,
                    "unit_price": float(m.unit_price),
                    "total": float(m.quantity * m.unit_price)
                })
            
            materials_cost = sum(item["total"] for item in materials_list)
            
            # Трудозатраты подраздела
            labor_items = db.query(ObjectLabor).filter(
                ObjectLabor.object_id == object_id,
                ObjectLabor.subsection_id == subsection.id
            ).all()
            
            labor_list = []
            for l in labor_items:
                labor_name = l.custom_name or (l.labor.name if l.labor else "Неизвестно")
                labor_list.append({
                    "id": l.id,
                    "name": labor_name,
                    "hours": float(l.hours),
                    "hourly_rate": float(l.hourly_rate),
                    "unit": l.unit or "",
                    "total": float(l.hours * l.hourly_rate)
                })
            
            labor_cost = sum(item["total"] for item in labor_list)
            
            # Задачи подраздела (упрощённая связь по названию)
            tasks = db.query(Task).filter(
                Task.object_id == object_id
            ).all()
            
            tasks_list = []
            for t in tasks:
                tasks_list.append({
                    "id": t.id,
                    "title": t.title,
                    "start_date": str(t.start_date) if t.start_date else None,
                    "end_date": str(t.end_date) if t.end_date else None,
                    "status": t.status
                })
            
            # Длительность (по задачам)
            duration = 0
            if tasks_list:
                task_dates = [(t["start_date"], t["end_date"]) for t in tasks_list if t["start_date"] and t["end_date"]]
                if task_dates:
                    from datetime import date
                    min_start = min(date.fromisoformat(d[0]) for d in task_dates)
                    max_end = max(date.fromisoformat(d[1]) for d in task_dates)
                    duration = (max_end - min_start).days
            
            subsection_data = {
                "id": subsection.id,
                "name": subsection.name,
                "description": subsection.description,
                "materials": materials_list,
                "labor": labor_list,
                "tasks": tasks_list,
                "materials_total": materials_cost,
                "labor_total": labor_cost,
                "grand_total": materials_cost + labor_cost,
                "duration_days": duration
            }
            
            section_data["subsections"].append(subsection_data)
        
        # Общая стоимость раздела
        section_total = sum(s["grand_total"] for s in section_data["subsections"])
        section_data["total"] = section_total
        
        result.append(section_data)
    
    return result