import requests
import json
from backend.memory import get_embedding, search_similar_layouts, store_layout_embedding

# Mock data matching the "Tricky" invoice
TRICKY_TEXT = "Invoice Ref: TRICKY-001. Vendor: TrickyCorp. We supplied 5 Gadgets at $100 each. Total Due: $500. Reference Order: 88888."
VENDOR = "TrickyCorp"

def test_learning_flow():
    print("--- Step 1: Initial Extraction (Expect Failure/Raw Data) ---")
    # We can't easily call the agent directly without mocking everything, 
    # but we can check what RAG retrieves.
    
    embedding = get_embedding(TRICKY_TEXT)
    results = search_similar_layouts(embedding)
    print(f"RAG Results before correction: {len(results)}")
    if results:
        print(f"Top match payload: {results[0].payload}")

    print("\n--- Step 2: Simulating Correction ---")
    corrected_data = {
        "invoice_id": "TRICKY-001",
        "vendor_name": "TrickyCorp",
        "po_number": "PO-88888", # The correction
        "total_amount": 500.0,
        "line_items": []
    }
    
    store_layout_embedding(VENDOR, embedding, corrected_data)
    print("Correction stored.")

    print("\n--- Step 3: Retry Extraction (Expect Retrieval) ---")
    results_after = search_similar_layouts(embedding)
    print(f"RAG Results after correction: {len(results_after)}")
    if results_after:
        print(f"Top match payload: {results_after[0].payload}")
        
        # Check if the retrieved layout has the corrected PO
        retrieved_po = results_after[0].payload['layout']['po_number']
        print(f"Retrieved PO from memory: {retrieved_po}")
        
        if retrieved_po == "PO-88888":
            print("SUCCESS: Memory retrieved the corrected PO format.")
        else:
            print("FAILURE: Memory did not return the corrected PO.")
    else:
        print("FAILURE: No results found after storing.")

if __name__ == "__main__":
    test_learning_flow()
