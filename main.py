import uvicorn
from fastapi import FastAPI

from engine import DetectorEngine
from server.webhook_handler import router, set_engine

app = FastAPI(title="GitHub Sentinel")
app.include_router(router)

engine = DetectorEngine.create()
set_engine(engine)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
