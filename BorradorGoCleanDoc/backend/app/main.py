from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.models import user, project, file, processing_job, agent_log, report, api_key
from app.routes import auth, projects, processing, websocket

# Crear tablas
Base.metadata.create_all(bind=engine)

# Inicializar app
app = FastAPI(
    title="GoCleanDoc API",
    description="API para limpieza y procesamiento de datos con multiagentes",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir rutas
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(processing.router)
app.include_router(websocket.router)

@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "ok",
        "service": "GoCleanDoc API",
        "version": "1.0.0"
    }

@app.get("/health")
async def health():
    """Endpoint para monitoreo"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
