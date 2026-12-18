import uvicorn
from backend.service import create_backend_app

app = create_backend_app()

if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="127.0.0.1", port=8000, reload=True)
