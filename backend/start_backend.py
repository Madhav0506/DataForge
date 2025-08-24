#!/usr/bin/env python3
"""
Startup script for the Data Cleaning Pipeline Backend
"""

import uvicorn
import os
import sys

# Add the parent directory to the path to import the pipeline
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    print("Starting Data Cleaning Pipeline Backend...")
    print("Server will be available at: http://localhost:8000")
    print("API documentation at: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
