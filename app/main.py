from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.utils.logger import logger
from app.api.routes import router as api_router
from app.api.dependencies import get_memory_manager, get_tool_registry


app = FastAPI(
    title="Travel Planner AI",
    version="0.1.0",
    description="Production-grade multi-agent travel planner API",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="", tags=["planner"])


@app.get("/", tags=["health"])
async def root():
    return {"message": "AI Travel Planner API Running"}


@app.on_event("startup")
async def on_startup():
    logger.info("Starting Travel Planner API")
    # Warm singletons (in-memory memory manager and tools)
    _ = get_memory_manager()
    _ = get_tool_registry()
    logger.info("Startup complete")


@app.on_event("shutdown")
async def on_shutdown():
    logger.info("Shutting down Travel Planner API")
    # nothing special to do for in-memory components
    logger.info("Shutdown complete")
