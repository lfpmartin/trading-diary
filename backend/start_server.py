#!/usr/bin/env python3
"""
Simple startup script for the Trading Diary backend server.
This script ensures the correct Python path is set and starts the server.
"""
import os
import sys
import subprocess

def main():
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Add the script directory to Python path so 'app' module can be found
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    
    print(f"Starting server from: {script_dir}")
    print(f"Python path includes: {script_dir in sys.path}")
    
    try:
        # Try to import the app to verify it works
        from app.main import app
        print("[OK] Successfully imported FastAPI app!")
        
        # Start the server using uvicorn
        import uvicorn
        print("[SERVER] Starting FastAPI server on http://localhost:8000")
        print("Press Ctrl+C to stop the server")
        
        uvicorn.run(
            "app.main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
        
    except ImportError as e:
        print(f"[ERROR] Import error: {e}")
        print("Make sure you're running this from the backend directory")
        print("And that all dependencies are installed")
        return 1
    except Exception as e:
        print(f"[ERROR] Error starting server: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)