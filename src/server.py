# Command to start the server
# python -m uvicorn src.server:app --reload --host 0.0.0.0 --port 8001

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.nn import functional
import yfinance as yf
from datetime import datetime, timedelta
from typing import List, Optional
from pandas import MultiIndex

app = FastAPI(
    docs_url="/docs",      # Default is "/docs", set to None to disable
    redoc_url="/redoc",    # Default is "/redoc", set to None to disable
    openapi_url="/openapi.json" # Required for Swagger to function
)

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
) 

MODEL_PATH = "./Model"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

model.eval()

# Supported Brazilian stock symbols


class TextInput(BaseModel):
    text: str

class CandlestickPoint(BaseModel):
    x: int  # Unix timestamp in milliseconds
    y: List[float]  # [open, high, low, close]

class TableDataPoint(BaseModel):
    date: str  # ISO format: YYYY-MM-DD
    open: float
    high: float
    low: float
    close: float
    volume: int

class StockDataResponse(BaseModel):
    symbol: str
    candlestick_points: List[CandlestickPoint]
    table_data: List[TableDataPoint]
    record_count: int

@app.get("/api/external-stock-data", response_model=StockDataResponse)
async def get_stock_data(
    symbol: str = Query(..., description="Stock symbol (e.g., ABEV3.SA)"),
    days: int = Query(365, description="Number of days of historical data")
):

    try:
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        print(f"Fetching data for {symbol} from {start_date.date()} to {end_date.date()}")
        
        # Fetch data from yfinance
        stock = yf.download(
            symbol, 
            start=start_date.strftime("%Y-%m-%d"),
            end=end_date.strftime("%Y-%m-%d"),
            progress=False
        )
        
        print(f"Downloaded data shape: {stock.shape}")
        print(f"Columns: {stock.columns.tolist()}")
        
        if stock.empty:
            print(f"No data returned from yfinance for {symbol}")
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        
        # Handle MultiIndex columns from yfinance (single ticker returns MultiIndex)
        if isinstance(stock.columns, MultiIndex):
            stock.columns = stock.columns.droplevel(1)
        
        print(f"Data before dropna: {len(stock)} rows")
        
        # Remove rows with NaN values ONLY in OHLCV columns
        stock = stock.dropna(subset=['Open', 'High', 'Low', 'Close', 'Volume'])
        
        print(f"Data after dropna: {len(stock)} rows")
        
        if stock.empty:
            raise HTTPException(status_code=404, detail=f"No valid data found for {symbol}")
        
        # Prepare candlestick points
        candlestick_points = []
        for i, date in enumerate(stock.index):
            try:
                timestamp_ms = int(date.timestamp() * 1000)
                candlestick_points.append({
                    "x": timestamp_ms,
                    "y": [
                        round(float(stock['Open'].iloc[i]), 2),
                        round(float(stock['High'].iloc[i]), 2),
                        round(float(stock['Low'].iloc[i]), 2),
                        round(float(stock['Close'].iloc[i]), 2)
                    ]
                })
            except (ValueError, TypeError) as e:
                print(f"Error processing candlestick row {i}: {e}")
                continue
        
        # Prepare table data
        table_data = []
        for i, date in enumerate(stock.index):
            try:
                table_data.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "open": round(float(stock['Open'].iloc[i]), 2),
                    "high": round(float(stock['High'].iloc[i]), 2),
                    "low": round(float(stock['Low'].iloc[i]), 2),
                    "close": round(float(stock['Close'].iloc[i]), 2),
                    "volume": int(float(stock['Volume'].iloc[i]))
                })
            except (ValueError, TypeError) as e:
                print(f"Error processing table row {i}: {e}")
                continue
        
        print(f"Processed {len(table_data)} rows successfully")
        
        if not table_data:
            raise HTTPException(status_code=404, detail=f"No valid data found for {symbol}")
        
        return {
            "symbol": symbol,
            "candlestick_points": candlestick_points,
            "table_data": table_data,
            "record_count": len(table_data)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Exception details: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/predict")
def predict_sentiment(input_data: TextInput):
    inputs = tokenizer(
        input_data.text,
        return_tensors="pt",
        truncation=True,
        padding=True
    )
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits
        probabilities = functional.softmax(logits, dim = 1)
        prediction = torch.argmax(logits, dim=1).item()

    labels = {
        0: "Positivo",
        1: "Negativo",
        2: "Neutro / Não se aplica"
    }

    percentages = {
        labels[i]: round(probabilities[0][i].item() * 100, 2)
        for i in range(len(labels))
    }

    return {"percentages": percentages}



@app.get("/")
async def root():
    return {"message": "The API is running Healthy"}
