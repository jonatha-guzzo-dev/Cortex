from fastapi import FastAPI

from app.routers import auth, health, notes

app = FastAPI(title="Cortex API")

app.include_router(health.router)
app.include_router(notes.router)
app.include_router(auth.router)