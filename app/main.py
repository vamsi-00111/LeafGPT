
from contextlib import asynccontextmanager

from fastapi import FastAPI

from config.CONFIG import settings
from helper.logs import logger
from helper.predicter import PredictionService
from api.routes.prediction import router as prediction_router
from api.routes.database import router as database_router
from api.routes.chat import router as chat_router
from api.routes.diagnosis import router as diagnosis_router
from api.routes.document_routes import router as document_router
from fastapi.middleware.cors import CORSMiddleware





@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting %s...", settings.app_name)

    # Load Faster R-CNN once
    app.state.prediction_service = PredictionService()

    # Chat service will be initialized on its first request
    app.state.chat_service = None

    logger.info("AgroDoctor AI services initialized")

    yield

    logger.info("Shutting down AgroDoctor AI...")


app = FastAPI(
    title=settings.app_name,
    description="AI-powered plant disease detection and agricultural assistance",
    version="1.0.0",
    lifespan=lifespan
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




app.include_router(prediction_router)
app.include_router(chat_router)
app.include_router(database_router)
app.include_router(diagnosis_router)
app.include_router(document_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to AgroDoctor AI",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "application": settings.app_name
    }
