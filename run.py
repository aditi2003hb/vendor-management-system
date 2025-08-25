import uvicorn
import os
from backend.main import app

if __name__ == "__main__":
    # Get the absolute path to the project root
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    
    # Run the application
    uvicorn.run(
        "backend.main:app",
        host="127.0.0.1",  # Changed from 0.0.0.0 to 127.0.0.1
        port=8000,
        reload=True,
        reload_dirs=[BASE_DIR]
    )