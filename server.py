from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from cascade_cli import run_cascade

app = FastAPI(title="Stock Cascade Finder")

class CascadeRequest(BaseModel):
    theme: str = Field(..., min_length=1)
    model: str = "gemini-flash-lite-latest"

@app.get("/")
def index():
    return FileResponse("index.html")

@app.post("/api/cascade")
def api_cascade(req: CascadeRequest):
    return run_cascade(req.theme, req.model)
