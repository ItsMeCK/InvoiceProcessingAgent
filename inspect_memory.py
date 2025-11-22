import json
from backend.memory import get_embedding, search_similar_layouts

# The text that triggered the correction
TRICKY_TEXT = "Invoice Ref: TRICKY-001. Vendor: TrickyCorp. We supplied 5 Gadgets at $100 each. Total Due: $500. Reference Order: 88888."

def inspect_memory():
    print("--- Querying Vector Memory for TrickyCorp ---")
    embedding = get_embedding(TRICKY_TEXT)
    results = search_similar_layouts(embedding)
    
    if results:
        best_match = results[0]
        print(f"Found Match! Score: {best_match.score}")
        print("Stored Payload:")
        print(json.dumps(best_match.payload, indent=2))
    else:
        print("No memory found.")

if __name__ == "__main__":
    inspect_memory()
