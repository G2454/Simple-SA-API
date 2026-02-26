# Command to start the server
# python -m uvicorn src.server:app --reload

from fastapi import FastAPI
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from torch.nn import functional

app = FastAPI() 

MODEL_PATH = "./Model"

tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_PATH)

model.eval()

class TextInput(BaseModel):
    text: str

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
    return {"message": "Hello World"}
