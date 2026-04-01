from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from database import engine, Base
import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Kshahrewar API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import auth, dashboard, roadmap, opportunities, resources, chat, xp

app.include_router(auth.router,          prefix="/auth",          tags=["Auth"])
app.include_router(dashboard.router,     prefix="/dashboard",     tags=["Dashboard"])
app.include_router(roadmap.router,       prefix="/roadmap",       tags=["Roadmap"])
app.include_router(opportunities.router, prefix="/opportunities",  tags=["Opportunities"])
app.include_router(resources.router,     prefix="/resources",     tags=["Resources"])
app.include_router(chat.router,          prefix="/chat",          tags=["Chat"])
app.include_router(xp.router,            prefix="/xp",            tags=["XP"])

app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

@app.get("/health")
def health():
    return {"status": "ok", "project": "Kshahrewar"}