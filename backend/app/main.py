from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import os
from dotenv import load_dotenv

# Import database setup
from .database import create_tables, get_db

# Import API routers
from .api.imports import router as imports_router
from .api.trades import router as trades_router
from .api.operations import router as operations_router
from .api.analysis import router as analysis_router
from .api.admin import router as admin_router

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Trading Diary API",
    description="API for tracking and analyzing Brazilian stock market trades",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],  # React frontend / Vite frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(imports_router,    prefix="/api/v1/imports",    tags=["imports"])
app.include_router(trades_router,     prefix="/api/v1/trades",     tags=["trades"])
app.include_router(operations_router, prefix="/api/v1/operations", tags=["operations"])
app.include_router(analysis_router,   prefix="/api/v1/analysis",   tags=["analysis"])
app.include_router(admin_router,      prefix="/api/v1/admin",      tags=["admin"])

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    await create_tables()

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Trading Diary API is running"}

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is operational"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)