from fastapi import FastAPI
import uvicorn

app = FastAPI(title="Test Server")

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    print("Starting test server...")
    uvicorn.run("minimal_server:app", host="127.0.0.1", port=8001)
