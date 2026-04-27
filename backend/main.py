from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import ingest, search

app = FastAPI(title="SearchFlow.ai API", version="0.1.0")

# CORS configuration
origins = [
    "http://localhost:5173",  # Dashboard
    "http://localhost:3000",  # Widget dev
    "*", # Allow all for widget embedding (restrict in prod)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "ok", "service": "searchflow-api"}

app.include_router(ingest.router, prefix="/api/v1", tags=["Ingestion"])
app.include_router(search.router, prefix="/api/v1", tags=["Search"])

@app.get("/")
async def root():
    return {"message": "Welcome to SearchFlow.ai API"}
