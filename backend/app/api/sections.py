from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import WorkSection, WorkSubsection, ObjectMaterial, ObjectLabor, Task
from sqlalchemy import func

router = APIRouter(prefix="/api/sections", tags=["Разделы и подразделы работ"])


@router.get("/object/{object_id}/structure")
def get_object_structure(object_id: int, db: Session = Depends(get_db)):
    """Полная структура объекта: разделы → подразделы → материалы/трудозатраты/задачи"""
    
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
            
            materials_cost = sum(float(m.quantity * m.unit_price) for m in materials)
            
            # Трудозатраты подраздела
            labor = db.query(ObjectLabor).filter(
                ObjectLabor.object_id == object_id,
                ObjectLabor.subsection_id == subsection.id
            ).all()
            
            labor_cost = sum(float(l.hours * l.hourly_rate) for l in labor)
            
            # Задачи подраздела (связаны через object_id и section_id)
            tasks = db.query(Task).filter(
                Task.object_id == object_id,
                Task.description.like(f"%{subsection.name}%")  # Упрощённая связь
            ).all()
            
            # Длительность задач
            if tasks:
                task_dates = [(t.start_date, t.end_date) for t in tasks if t.start_date and t.end_date]
                if task_dates:
                    min_start = min(d[0] for d in task_dates)
                    max_end = max(d[1] for d in task_dates)
                    duration = (max_end - min_start).days
                else:
                    duration = 0
            else:
                duration = 0
            
            subsection_data = {
                "id": subsection.id,
                "name": subsection.name,
                "description": subsection.description,
                "materials": [
                    {
                        "id": m.id,
                        "name": m.custom_name or m.material.name if m.material else m.custom_name,
                        "quantity": float(m.quantity),
                        "unit": m.material.unit if m.material else "шт",
                        "unit_price": float(m.unit_price),
                        "total": materials_cost
                    }
                    for m in materials
                ],
                "labor": [
                    {
                        "id": l.id,
                        "name": l.custom_name or l.labor.name if l.labor else l.custom_name,
                        "hours": float(l.hours),
                        "hourly_rate": float(l.hourly_rate),
                        "total": labor_cost
                    }
                    for l in labor
                ],
                "tasks": [
                    {
                        "id": t.id,
                        "title": t.title,
                        "start_date": str(t.start_date) if t.start_date else None,
                        "end_date": str(t.end_date) if t.end_date else None,
                        "status": t.status
                    }
                    for t in tasks
                ],
                "materials_total": materials_cost,
                "labor_total": labor_cost,
                "grand_total": materials_cost + labor_cost,
                "duration_days": duration
            }
            
            section_data["subsections"].append(subsection_data)
        
        # Общая стоимость раздела
        section_total = sum(
            s["grand_total"] for s in section_data["subsections"]
        )
        section_data["total"] = section_total
        
        result.append(section_data)
    
    return result