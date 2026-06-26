from sqlalchemy import Column, Integer, String, Text, Date, DateTime, Float, Boolean, ForeignKey, DECIMAL
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200))
    role = Column(String(50), nullable=False, default="viewer")
    telegram_id = Column(String(100))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    created_objects = relationship("Object", foreign_keys="Object.created_by", back_populates="creator")


class Position(Base):
    __tablename__ = "positions"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    base_salary = Column(DECIMAL(10, 2), default=0)
    description = Column(Text)

    # Связи
    workers = relationship("Worker", back_populates="position")


class WorkSection(Base):
    __tablename__ = "work_sections"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    display_order = Column(Integer, default=0)
    description = Column(Text)

    # Связи
    subsections = relationship("WorkSubsection", back_populates="section", cascade="all, delete-orphan")


class WorkSubsection(Base):
    __tablename__ = "work_subsections"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    section_id = Column(Integer, ForeignKey("tgi.work_sections.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(200), nullable=False)
    display_order = Column(Integer, default=0)
    description = Column(Text)

    # Связи
    section = relationship("WorkSection", back_populates="subsections")
    object_materials = relationship("ObjectMaterial", back_populates="subsection")
    object_labor = relationship("ObjectLabor", back_populates="subsection")


class MaterialsCatalog(Base):
    __tablename__ = "materials_catalog"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    unit = Column(String(50), nullable=False)
    base_price = Column(DECIMAL(10, 2), default=0)
    category = Column(String(100))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class LaborCatalog(Base):
    __tablename__ = "labor_catalog"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    unit = Column(String(50), nullable=False)
    base_rate = Column(DECIMAL(10, 2), default=0)
    category = Column(String(100))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Worker(Base):
    __tablename__ = "workers"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(200), nullable=False)
    position_id = Column(Integer, ForeignKey("tgi.positions.id", ondelete="SET NULL"))
    phone = Column(String(50))
    email = Column(String(100))
    hourly_rate = Column(DECIMAL(10, 2), default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    position = relationship("Position", back_populates="workers")


class Object(Base):
    __tablename__ = "objects"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    address = Column(String(500))
    total_area = Column(DECIMAL(10, 2))
    useful_area = Column(DECIMAL(10, 2))
    status = Column(String(50), default="active")
    start_date = Column(Date)
    end_date = Column(Date)
    created_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    creator = relationship("User", foreign_keys=[created_by], back_populates="created_objects")
    photos = relationship("ObjectPhoto", back_populates="object", cascade="all, delete-orphan")
    documents = relationship("ObjectDocument", back_populates="object", cascade="all, delete-orphan")
    materials = relationship("ObjectMaterial", back_populates="object", cascade="all, delete-orphan")
    labor = relationship("ObjectLabor", back_populates="object", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="object", cascade="all, delete-orphan")


class ObjectPhoto(Base):
    __tablename__ = "object_photos"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("tgi.objects.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(200))
    display_order = Column(Integer, default=0)
    uploaded_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи
    object = relationship("Object", back_populates="photos")


class ObjectDocument(Base):
    __tablename__ = "object_documents"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("tgi.objects.id", ondelete="CASCADE"), nullable=False)
    doc_type = Column(String(50), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_name = Column(String(200))
    uploaded_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи
    object = relationship("Object", back_populates="documents")


class ObjectMaterial(Base):
    __tablename__ = "object_materials"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("tgi.objects.id", ondelete="CASCADE"), nullable=False)
    subsection_id = Column(Integer, ForeignKey("tgi.work_subsections.id", ondelete="CASCADE"), nullable=False)
    material_id = Column(Integer, ForeignKey("tgi.materials_catalog.id", ondelete="SET NULL"))
    quantity = Column(DECIMAL(12, 3), nullable=False, default=0)
    unit_price = Column(DECIMAL(12, 2), nullable=False, default=0)
    unit = Column(String(50), nullable=True)
    #total_price = Column(DECIMAL(12, 2))  # Вычисляемое поле в БД
    is_custom = Column(Boolean, default=False)
    custom_name = Column(String(200))
    created_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    object = relationship("Object", back_populates="materials")
    subsection = relationship("WorkSubsection", back_populates="object_materials")
    material = relationship("MaterialsCatalog")


class ObjectLabor(Base):
    __tablename__ = "object_labor"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("tgi.objects.id", ondelete="CASCADE"), nullable=False)
    subsection_id = Column(Integer, ForeignKey("tgi.work_subsections.id", ondelete="CASCADE"), nullable=False)
    labor_id = Column(Integer, ForeignKey("tgi.labor_catalog.id", ondelete="SET NULL"))
    hours = Column(DECIMAL(10, 2), nullable=False, default=0)
    hourly_rate = Column(DECIMAL(10, 2), nullable=False, default=0)
    unit = Column(String, nullable=True)
    #total_cost = Column(DECIMAL(12, 2))  # Вычисляемое поле в БД
    is_custom = Column(Boolean, default=False)
    custom_name = Column(String(200))
    created_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    object = relationship("Object", back_populates="labor")
    subsection = relationship("WorkSubsection", back_populates="object_labor")
    labor = relationship("LaborCatalog")
    assigned_workers = relationship("ObjectLaborWorker", back_populates="object_labor", cascade="all, delete-orphan")


class ObjectLaborWorker(Base):
    __tablename__ = "object_labor_workers"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_labor_id = Column(Integer, ForeignKey("tgi.object_labor.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(Integer, ForeignKey("tgi.workers.id", ondelete="CASCADE"), nullable=False)
    hours_assigned = Column(DECIMAL(10, 2), default=0)
    role = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи
    object_labor = relationship("ObjectLabor", back_populates="assigned_workers")
    worker = relationship("Worker")


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    object_id = Column(Integer, ForeignKey("tgi.objects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    actual_end_date = Column(Date)
    status = Column(String(20), default="planned")
    priority = Column(String(10), default="medium")
    created_by = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Связи
    object = relationship("Object", back_populates="tasks")
    assigned_workers = relationship("TaskWorker", back_populates="task", cascade="all, delete-orphan")


class TaskWorker(Base):
    __tablename__ = "task_workers"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tgi.tasks.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(Integer, ForeignKey("tgi.workers.id", ondelete="CASCADE"), nullable=False)
    role = Column(String(50))
    hours_planned = Column(DECIMAL(10, 2), default=0)
    hours_actual = Column(DECIMAL(10, 2), default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Связи
    task = relationship("Task", back_populates="assigned_workers")
    worker = relationship("Worker")


class AuditLog(Base):
    __tablename__ = "audit_log"
    __table_args__ = {"schema": "tgi"}

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("tgi.users.id", ondelete="SET NULL"))
    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer)
    old_value = Column(Text)  # JSON в БД, но в SQLAlchemy используем Text
    new_value = Column(Text)  # JSON в БД, но в SQLAlchemy используем Text
    timestamp = Column(DateTime(timezone=True), server_default=func.now())