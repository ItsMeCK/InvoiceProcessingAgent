from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, Dict, Any
from agents import IngestionAgent, ExtractionAgent, ValidationAgent
from models import InvoiceData, ValidationResult

# Define the state of the graph
class AgentState(TypedDict):
    email_data: Optional[Dict[str, Any]]
    invoice_text: Optional[str]
    extracted_data: Optional[InvoiceData]
    validation_result: Optional[ValidationResult]
    status: str # "processing", "needs_review", "completed"

# Initialize Agents
ingestion = IngestionAgent()
extraction = ExtractionAgent()
validation = ValidationAgent()

# Node Functions
import random

# ... (imports)

def ingest_node(state: AgentState):
    # Pick a random email to simulate different incoming invoices
    emails = ingestion.fetch_emails()
    email = random.choice(emails) if emails else None
    return {"email_data": email, "invoice_text": email["body"] if email else ""}

def extract_node(state: AgentState):
    text = state["invoice_text"]
    data = extraction.extract(text)
    return {"extracted_data": data}

def validate_node(state: AgentState):
    data = state["extracted_data"]
    result = validation.validate(data)
    return {"validation_result": result}

def route_node(state: AgentState):
    result = state["validation_result"]
    if result.is_valid:
        return "auto_post"
    else:
        return "human_review"

def auto_post_node(state: AgentState):
    # Simulate posting to ERP
    print(f"Posting Invoice {state['extracted_data'].invoice_id} to ERP...")
    return {"status": "completed"}

def human_review_node(state: AgentState):
    # In a real app, this would persist state to DB for frontend to fetch
    print(f"Invoice {state['extracted_data'].invoice_id} sent to Human Review.")
    return {"status": "needs_review"}

# Build the Graph
workflow = StateGraph(AgentState)

workflow.add_node("ingest", ingest_node)
workflow.add_node("extract", extract_node)
workflow.add_node("validate", validate_node)
workflow.add_node("auto_post", auto_post_node)
workflow.add_node("human_review", human_review_node)

workflow.set_entry_point("ingest")
workflow.add_edge("ingest", "extract")
workflow.add_edge("extract", "validate")

workflow.add_conditional_edges(
    "validate",
    route_node,
    {
        "auto_post": "auto_post",
        "human_review": "human_review"
    }
)

workflow.add_edge("auto_post", END)
workflow.add_edge("human_review", END)

app_workflow = workflow.compile()
