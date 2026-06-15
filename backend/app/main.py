from fastapi import FastAPI
from .database import engine, Base

# Создаём все таблицы (если их нет)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="TGI Construction Manager API",
    description="API для управления строительными проектами",
    version="1.0.0"
)

@app.get("/")
def read_root():
    return {"message": "TGI Construction Manager API is running!"}

@app.get("/health")
def health_check():
    return {"status": "ok"}