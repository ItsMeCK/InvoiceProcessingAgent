import json
import os
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from models import InvoiceData, LineItem, ValidationResult
from memory import search_similar_layouts, get_embedding

# Initialize LLM
llm = ChatOpenAI(model="gpt-4o", temperature=0)

class IngestionAgent:
    def fetch_emails(self) -> List[Dict[str, Any]]:
        # Mock email inbox - keeping this mock for now as requested
        return [
            {"id": "email_1", "subject": "Invoice from Acme", "body": "Please find attached invoice for Acme Corp. Invoice # INV-2024-001. PO # PO-999. Date: 2024-11-20. Items: Widget A (10 @ $50), Widget B (5 @ $110). Total: $1050.00", "attachment": "invoice_acme.pdf"},
            {"id": "email_2", "subject": "Service Bill", "body": "Bill for services. Invoice ID: SERV-777. Vendor: ServicePros. Total: $500. Description: Consulting hours.", "attachment": "bill_service.pdf"},
            {"id": "email_3", "subject": "Invoice from TrickyCorp", "body": "Invoice Ref: TRICKY-001. Vendor: TrickyCorp. We supplied 5 Gadgets at $100 each. Total Due: $500. Reference Order: 88888.", "attachment": "invoice_tricky.pdf"},
            {"id": "email_4", "subject": "New Order from TrickyCorp", "body": "Invoice Ref: TRICKY-002. Vendor: TrickyCorp. 20 Widgets @ $10. Total: $200. Reference Order: 99999.", "attachment": "invoice_tricky_2.pdf"}
        ]

class ExtractionAgent:
    def extract(self, document_text: str) -> InvoiceData:
        # 1. RAG: Retrieve similar layouts
        query_embedding = get_embedding(document_text)
        similar_layouts = search_similar_layouts(query_embedding)
        
        context = ""
        if similar_layouts:
            # We use the payload of the most similar layout as few-shot context or rules
            # Assuming payload contains 'layout' which is the corrected JSON structure
            best_match = similar_layouts[0]
            print(f"DEBUG: Found similar layout from vendor: {best_match.payload.get('vendor')}")
            print(f"DEBUG: Layout payload: {best_match.payload}")
            context = f"Found similar past invoice from vendor '{best_match.payload.get('vendor')}'. Use this structure as a guide: {json.dumps(best_match.payload.get('layout'))}"
        else:
            print("DEBUG: No similar layouts found.")

        # 2. LLM Extraction
        parser = JsonOutputParser(pydantic_object=InvoiceData)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are an expert invoice extraction agent. Extract structured data from the invoice text. \n{format_instructions}\n\nIMPORTANT: If 'Context from past similar invoices' is provided, you MUST follow its structure and formatting rules. For example, if the context shows a PO Number starting with 'PO-', you must format the extracted PO number similarly, even if the text only says 'Reference: 123'."),
            ("user", "Context from past similar invoices:\n{context}\n\nInvoice Text:\n{text}")
        ])

        chain = prompt | llm | parser
        
        try:
            extracted_data = chain.invoke({
                "format_instructions": parser.get_format_instructions(),
                "context": context,
                "text": document_text
            })
            print(f"DEBUG: Extracted Data: {extracted_data}")
            return InvoiceData(**extracted_data)
        except Exception as e:
            print(f"Extraction Error: {e}")
            # Fallback to empty/error state
            return InvoiceData(
                invoice_id="ERROR",
                vendor_name="Extraction Failed",
                total_amount=0.0,
                line_items=[]
            )

class ValidationAgent:
    def validate(self, invoice: InvoiceData) -> ValidationResult:
        errors = []
        
        # 1. Math Check
        calculated_total = sum(item.total for item in invoice.line_items)
        # Allow small float tolerance
        if abs(calculated_total - invoice.total_amount) > 0.05:
            errors.append(f"Math Mismatch: Line items sum {calculated_total} != Total {invoice.total_amount}")
            
        # 2. PO Check (Mock)
        if invoice.po_number and invoice.po_number.startswith("PO-"):
            # Simulate PO match
            pass
        elif invoice.po_number:
             errors.append(f"Invalid PO Format: {invoice.po_number}")
        
        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            confidence_score=1.0 if len(errors) == 0 else 0.5
        )
