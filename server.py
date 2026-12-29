from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, field_validator
from cascade_cli import run_cascade

app = FastAPI(title="Stock Cascade Finder")

class CascadeRequest(BaseModel):
    theme: str = Field(..., min_length=1)
    model: str = "gemini-flash-lite-latest"

    @field_validator("theme")
    @classmethod
    def validate_theme_not_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("theme must not be blank")
        return stripped

@app.get("/")
def index():
    return FileResponse("index.html")

@app.post("/api/cascade")
def api_cascade(req: CascadeRequest):
    return run_cascade(req.theme, req.model)
