from fastapi import FastAPI
from .api import objects
from .api import estimates
from .api import costs
from .api import tasks
from .api import workers
from .api import positions
from .api import catalogs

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
app.include_router(workers.router)
app.include_router(positions.router)
app.include_router(catalogs.router)


@app.get("/")
def read_root():
    return {"message": "TGI Construction Manager API is running!"}


@app.get("/health")
def health_check():
    return {"status": "ok"}