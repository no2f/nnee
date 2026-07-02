from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI(title="SmartShield")

@app.get("/")
async def root():
    return FileResponse('static/index.html')

app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    print("=" * 50)
    print("Starting SmartShield Server...")
    print("=" * 50)
    uvicorn.run(
        "simple_server:app",
        host="127.0.0.1",
        port=8000,
        log_level="info",
        access_log=True
    )
