#!/usr/bin/env python3
"""
Simple startup script for the trading diary backend server.
This script ensures the correct Python path and imports.
"""
import os
import sys

# Ensure we're in the backend directory
backend_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(backend_dir)

# Add the backend directory to Python path
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

print(f"Starting server from: {backend_dir}")
print(f"Python path: {sys.path[:3]}...")

try:
    # Import the FastAPI app
    from app.main import app
    print("[OK] Successfully imported FastAPI app")
    
    # Import uvicorn
    import uvicorn
    print("[OK] Successfully imported uvicorn")
    
    # Run the server
    print("[SERVER] Starting server on http://0.0.0.0:8000")
    print("[INFO] Press Ctrl+C to stop the server")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
    
except ImportError as e:
    print(f"[ERROR] Import error: {e}")
    print("Make sure you're running this from the backend directory")
    print("And that all dependencies are installed")
    sys.exit(1)
except Exception as e:
    print(f"[ERROR] Error starting server: {e}")
    sys.exit(1)