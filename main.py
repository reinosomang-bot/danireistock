from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from processor import parse_csv, calculate_portfolio
from models import PortfolioSummary
import shutil
import os

app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_FILE = "data.csv"

@app.get("/")
def read_root():
    return {"message": "Portfolio Dashboard API"}

@app.get("/api/portfolio", response_model=PortfolioSummary)
def get_portfolio():
    if not os.path.exists(DATA_FILE):
        raise HTTPException(status_code=404, detail="Data file not found. Please upload a CSV.")
    
    try:
        df = parse_csv(DATA_FILE)
        summary = calculate_portfolio(df)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        with open(DATA_FILE, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        return {"message": "File uploaded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
