from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


# ========== БАЗОВЫЕ СХЕМЫ ==========

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = None
    role: str = Field(default="viewer", pattern="^(admin|manager|viewer)$")
    telegram_id: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    telegram_id: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== ДОЛЖНОСТИ ==========

class PositionBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    base_salary: Optional[Decimal] = Field(default=0, ge=0)
    description: Optional[str] = None


class PositionCreate(PositionBase):
    pass


class PositionUpdate(BaseModel):
    name: Optional[str] = None
    base_salary: Optional[Decimal] = None
    description: Optional[str] = None


class PositionResponse(PositionBase):
    id: int

    class Config:
        from_attributes = True


# ========== РАЗДЕЛЫ И ПОДРАЗДЕЛЫ ==========

class WorkSectionBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    display_order: int = Field(default=0, ge=0)
    description: Optional[str] = None


class WorkSectionCreate(WorkSectionBase):
    pass


class WorkSectionResponse(WorkSectionBase):
    id: int

    class Config:
        from_attributes = True


class WorkSubsectionBase(BaseModel):
    section_id: int
    name: str = Field(..., min_length=2, max_length=200)
    display_order: int = Field(default=0, ge=0)
    description: Optional[str] = None


class WorkSubsectionCreate(WorkSubsectionBase):
    pass


class WorkSubsectionResponse(WorkSubsectionBase):
    id: int
    section: WorkSectionResponse

    class Config:
        from_attributes = True


# ========== СПРАВОЧНИКИ МАТЕРИАЛОВ И ТРУДОЗАТРАТ ==========

class MaterialsCatalogBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    unit: str = Field(..., min_length=1, max_length=50)
    base_price: Optional[Decimal] = Field(default=0, ge=0)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    is_active: bool = True


class MaterialsCatalogCreate(MaterialsCatalogBase):
    pass


class MaterialsCatalogUpdate(BaseModel):
    name: Optional[str] = None
    unit: Optional[str] = None
    base_price: Optional[Decimal] = None
    category: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class MaterialsCatalogResponse(MaterialsCatalogBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LaborCatalogBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    unit: str = Field(..., min_length=1, max_length=50)
    base_rate: Optional[Decimal] = Field(default=0, ge=0)
    category: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    is_active: bool = True


class LaborCatalogCreate(LaborCatalogBase):
    pass


class LaborCatalogUpdate(BaseModel):
    name: Optional[str] = None
    unit: Optional[str] = None
    base_rate: Optional[Decimal] = None
    category: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class LaborCatalogResponse(LaborCatalogBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== РАБОТНИКИ ==========

class WorkerBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=200)
    position_id: Optional[int] = None
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=100)
    hourly_rate: Optional[Decimal] = Field(default=0, ge=0)


class WorkerCreate(WorkerBase):
    pass


class WorkerUpdate(BaseModel):
    full_name: Optional[str] = None
    position_id: Optional[int] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    hourly_rate: Optional[Decimal] = None
    is_active: Optional[bool] = None


class WorkerResponse(WorkerBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    position: Optional[PositionResponse] = None

    class Config:
        from_attributes = True


# ========== ОБЪЕКТЫ (ПРОЕКТЫ) ==========

class ObjectBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    address: Optional[str] = Field(None, max_length=500)
    total_area: Optional[Decimal] = Field(None, ge=0)
    useful_area: Optional[Decimal] = Field(None, ge=0)
    status: str = Field(default="active", pattern="^(active|completed|frozen)$")
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ObjectCreate(ObjectBase):
    pass


class ObjectUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    total_area: Optional[Decimal] = None
    useful_area: Optional[Decimal] = None
    status: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class ObjectResponse(ObjectBase):
    id: int
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== МАТЕРИАЛЫ НА ОБЪЕКТЕ ==========

class ObjectMaterialBase(BaseModel):
    object_id: int
    subsection_id: int
    material_id: Optional[int] = None
    quantity: Decimal = Field(..., ge=0)
    unit_price: Decimal = Field(..., ge=0)
    is_custom: bool = False
    custom_name: Optional[str] = Field(None, max_length=200)


class ObjectMaterialCreate(ObjectMaterialBase):
    pass


class ObjectMaterialUpdate(BaseModel):
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    is_custom: Optional[bool] = None
    custom_name: Optional[str] = None


class ObjectMaterialResponse(ObjectMaterialBase):
    id: int
    total_price: Optional[Decimal] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    material: Optional[MaterialsCatalogResponse] = None
    subsection: Optional[WorkSubsectionResponse] = None

    class Config:
        from_attributes = True


# ========== ТРУДОЗАТРАТЫ НА ОБЪЕКТЕ ==========

class ObjectLaborBase(BaseModel):
    object_id: int
    subsection_id: int
    labor_id: Optional[int] = None
    hours: Decimal = Field(..., ge=0)
    hourly_rate: Decimal = Field(..., ge=0)
    is_custom: bool = False
    custom_name: Optional[str] = Field(None, max_length=200)


class ObjectLaborCreate(ObjectLaborBase):
    pass


class ObjectLaborUpdate(BaseModel):
    hours: Optional[Decimal] = None
    hourly_rate: Optional[Decimal] = None
    is_custom: Optional[bool] = None
    custom_name: Optional[str] = None


class ObjectLaborResponse(ObjectLaborBase):
    id: int
    total_cost: Optional[Decimal] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    labor: Optional[LaborCatalogResponse] = None
    subsection: Optional[WorkSubsectionResponse] = None

    class Config:
        from_attributes = True


# ========== ЗАДАЧИ ==========

class TaskBase(BaseModel):
    object_id: int
    title: str = Field(..., min_length=2, max_length=200)
    description: Optional[str] = None
    start_date: date
    end_date: date
    status: str = Field(default="planned", pattern="^(planned|in_progress|completed|overdue|cancelled)$")
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    status: Optional[str] = None
    priority: Optional[str] = None


class TaskResponse(TaskBase):
    id: int
    actual_end_date: Optional[date] = None
    created_by: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ========== СХЕМЫ ДЛЯ РАСЧЁТОВ ==========

class SubsectionCostResponse(BaseModel):
    subsection_id: int
    subsection_name: str
    materials_total: Decimal
    labor_total: Decimal
    total: Decimal


class SectionCostResponse(BaseModel):
    section_id: int
    section_name: str
    subsections: List[SubsectionCostResponse]
    section_materials_total: Decimal
    section_labor_total: Decimal
    section_grand_total: Decimal


class ObjectTotalCostResponse(BaseModel):
    object_id: int
    total_materials: Decimal
    total_labor: Decimal
    grand_total: Decimal


# ========== СХЕМЫ ДЛЯ ДАШБОРДА ==========

class DashboardMetricsResponse(BaseModel):
    active_objects: int
    total_materials: Decimal
    total_labor_hours: Decimal
    overdue_tasks: int