import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from app.router import router
from app.scoring import MODEL_VERSION

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Lead Conversion Prediction API", version=MODEL_VERSION,
              description="Explainable lead conversion scoring. Works fully without any LLM.")

@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/docs")

app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail": "Request validation failed.", "errors": jsonable_encoder(exc.errors())})
