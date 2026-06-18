from fastapi import FastAPI
from .api import objects
from .api import estimates
from .api import costs
from .api import tasks
from .api import sections
from .api import materials  # ← ДОБАВИТЬ
from .api import labor  # ← ДОБАВИТЬ

app = FastAPI(
    title="TGI Construction Manager API",
    description="API для управления строительными проектами",
    version="1.0.0"
)

# Подключаем роутеры
app.include_router(objects.router)
app.include_router(estimates.router)
app.include_router(costs.router)
app.include_router(tasks.router)
app.include_router(sections.router)
app.include_router(materials.router)  # ← ДОБАВИТЬ
app.include_router(labor.router)  # ← ДОБАВИТЬ

@app.get("/")
def read_root():
    return {"message": "TGI Construction Manager API is running!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}