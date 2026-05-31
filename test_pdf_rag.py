import time
from vector_store import InMemoryVectorStore
from classifier import QueryClassifier
from pipelines import SingleHopPipeline, MultiHopPipeline
from pdf_parser import extract_text_from_pdf, chunk_text
from config import SINGLE_HOP_THRESHOLD

def main():
    print("==================================================================")
    # 1. Parse and chunk
    pdf_path = r"e:\code\POC\sample.pdf"
    text = extract_text_from_pdf(pdf_path)
    chunks = chunk_text(text, chunk_size=500, overlap=100)
    
    # 2. Index in local TF-IDF store
    vector_store = InMemoryVectorStore()
    vector_store.add_documents(chunks)
    
    # 3. Initialize pipelines
    classifier = QueryClassifier()
    single_hop_pipeline = SingleHopPipeline(vector_store)
    multi_hop_pipeline = MultiHopPipeline(vector_store)
    
    # 4. Run test query
    query = "What kind of file is this?"
    print(f"\nTesting Query: \"{query}\"")
    
    # Classification
    classification = classifier.classify(query)
    complexity = classification.get("complexity", "single_hop")
    confidence = classification.get("confidence", 0.0)
    reasoning = classification.get("reasoning", "")
    print(f"Classification: {complexity.upper()} (Confidence: {confidence:.2f})")
    print(f"Reasoning: {reasoning}")
    
    # Route and run
    if complexity == "single_hop" and confidence >= SINGLE_HOP_THRESHOLD:
        print("Routing to: Single-Hop Pipeline")
        result = single_hop_pipeline.run(query)
    else:
        print("Routing to: Multi-Hop Pipeline")
        result = multi_hop_pipeline.run(query)
        
    print("\nResponse:")
    print("-" * 50)
    print(result["answer"])
    print("-" * 50)
    print("==================================================================")

if __name__ == "__main__":
    main()
