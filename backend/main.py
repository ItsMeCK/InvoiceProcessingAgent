from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from workflow import app_workflow
from memory import store_layout_embedding, init_vector_db
from models import InvoiceData

app = FastAPI(title="Agentic Invoice Processor")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Vector DB on startup
@app.on_event("startup")
async def startup_event():
    init_vector_db()

@app.post("/run_workflow")
async def run_workflow():
    """
    Triggers the agentic workflow.
    """
    initial_state = {
        "email_data": None,
        "invoice_text": None,
        "extracted_data": None,
        "validation_result": None,
        "status": "start"
    }
    result = app_workflow.invoke(initial_state)
    return result

class CorrectionRequest(BaseModel):
    original_text: str
    corrected_data: InvoiceData
    vendor_name: str

@app.post("/submit_correction")
async def submit_correction(request: CorrectionRequest):
    """
    Receives human correction, updates Vector DB (learning), and returns success.
    """
    # Generate real embedding for the text
    from memory import get_embedding
    embedding = get_embedding(request.original_text)
    
    store_layout_embedding(
        vendor_name=request.vendor_name,
        embedding=embedding,
        layout_data=request.corrected_data.dict()
    )
    
    return {"message": "Correction received and learned."}

@app.get("/")
def read_root():
    return {"message": "Agentic Invoice Processor API is running"}

