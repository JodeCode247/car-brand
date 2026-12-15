from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.infrastructure.routes.index import register_routes
from app.core.exceptions.register import setup_exception_handlers

def create_application() -> FastAPI:

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield

    origins = [
    "http://localhost:3000",
    "https://www.byzaa.shop",
    "https://byzaa.shop",   
    ]


    app = FastAPI(lifespan=lifespan,
                title=settings.PROJECT_NAME,
                docs_url="/docs",
                redoc_url="/redoc")

    app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

    register_routes(app)

    setup_exception_handlers(app)

    @app.get("/health", tags=["Infrastructure Monitoring Systems"])
    async def readiness_liveness_probe():
        return {"status": "healthy", "monitored_layer": "all systems operating nominally"}
    
    @app.get("/")
    async def check_running():
        return {
            "status":"the server is running"
        }

    return app

app = create_application()
