import os
import sys
import time
from config import SINGLE_HOP_THRESHOLD
from vector_store import InMemoryVectorStore
from classifier import QueryClassifier
from pipelines import SingleHopPipeline, MultiHopPipeline
from pdf_parser import extract_text_from_pdf, chunk_text

def main():
    print("==================================================================")
    print("                 QUERY-ADAPTIVE PDF RAG SYSTEM                   ")
    print("==================================================================\n")

    # Get PDF file path
    pdf_path = ""
    while not pdf_path:
        user_input = input("Enter path to PDF file (e.g., e:\\document.pdf): ").strip()
        if not user_input:
            print("Path cannot be empty. Please enter a valid PDF file path.")
            continue
        
        # Strip potential wrapping quotes from path (common when dragging and dropping in Windows)
        user_input = user_input.strip('"\'')
        
        if not os.path.exists(user_input):
            print(f"Error: File '{user_input}' does not exist. Please try again.")
            continue
            
        if not user_input.lower().endswith(".pdf"):
            print("Error: The file must be a PDF document. Please try again.")
            continue
            
        pdf_path = user_input

    # Initialize RAG components
    vector_store = InMemoryVectorStore()
    classifier = QueryClassifier()
    single_hop_pipeline = SingleHopPipeline(vector_store)
    multi_hop_pipeline = MultiHopPipeline(vector_store)

    # Extract and Index
    try:
        start_time = time.time()
        text = extract_text_from_pdf(pdf_path)
        
        if not text.strip():
            print("\nWarning: No text could be extracted from this PDF. It might be scanned or image-only.")
            print("Attempting to run search anyway, but results may be empty.")
            
        chunks = chunk_text(text, chunk_size=1000, overlap=200)
        vector_store.add_documents(chunks)
        index_latency = (time.time() - start_time) * 1000
        print(f"Index created in {index_latency:.2f} ms.\n")
    except Exception as e:
        print(f"\nFailed to process PDF: {e}")
        sys.exit(1)

    print("--- RAG INITIALIZATION COMPLETE ---")
    print("Type your questions below. Type 'exit' or 'quit' to close the session.\n")

    while True:
        try:
            query = input("\nAsk a question: ").strip()
            if not query:
                continue
                
            if query.lower() in ["exit", "quit"]:
                print("Exiting session. Goodbye!")
                break
                
            print("\n" + "="*70)
            print(f"QUERY: \"{query}\"")
            print("="*70)

            # 1. Complexity Classification
            print("\n[Step 1: Complexity Classification]")
            start_class = time.time()
            classification = classifier.classify(query)
            class_time = (time.time() - start_class) * 1000
            
            complexity = classification.get("complexity", "multi_hop")
            confidence = classification.get("confidence", 0.0)
            reasoning = classification.get("reasoning", "")
            
            print(f"  * Classified as: {complexity.upper()}")
            print(f"  * Confidence:     {confidence:.2f}")
            print(f"  * Reasoning:      {reasoning}")
            print(f"  * Latency:        {class_time:.2f} ms")

            # 2. Dynamic Routing Decision
            print("\n[Step 2: Routing Execution]")
            start_pipeline = time.time()
            
            if complexity == "single_hop" and confidence >= SINGLE_HOP_THRESHOLD:
                print("  * Decision: ROUTING TO SINGLE-HOP PIPELINE (FAST PATH)")
                result = single_hop_pipeline.run(query)
                pipeline_time = (time.time() - start_pipeline) * 1000
                
                # Print trace details
                print("\n[Trace: Single-Hop Pipeline]")
                print("  * Retrieved PDF Chunks:")
                for i, doc in enumerate(result["retrieved_documents"]):
                    print(f"    Chunk {i+1} (first 100 chars): {doc[:100]}...")
                print(f"  * Latency: {pipeline_time:.2f} ms")
            else:
                if complexity == "single_hop" and confidence < SINGLE_HOP_THRESHOLD:
                    print(f"  * Decision: Routing to Multi-Hop (Confidence {confidence:.2f} < Threshold {SINGLE_HOP_THRESHOLD})")
                else:
                    print("  * Decision: ROUTING TO MULTI-HOP PIPELINE (REASONING PATH)")
                
                result = multi_hop_pipeline.run(query)
                pipeline_time = (time.time() - start_pipeline) * 1000
                
                # Print trace details
                print("\n[Trace: Multi-Hop Pipeline]")
                print("  * Step 2.1 (Hop 1 Retrieval):")
                for i, doc in enumerate(result["hop1_documents"]):
                    print(f"    Chunk {i+1} (first 100 chars): {doc[:100]}...")
                print(f"  * Step 2.2 (LLM Sub-query Generation):")
                print(f"    - Sub-query: \"{result['sub_query']}\"")
                print("  * Step 2.3 (Hop 2 Retrieval):")
                for i, doc in enumerate(result["hop2_documents"]):
                    print(f"    Chunk {i+1} (first 100 chars): {doc[:100]}...")
                print("  * Step 2.4 (Synthesized Context Chunks):")
                for i, doc in enumerate(result["synthesized_documents"]):
                    print(f"    Chunk {i+1} (first 100 chars): {doc[:100]}...")
                print(f"  * Latency: {pipeline_time:.2f} ms")

            # 3. Final Output & Metrics
            total_time = class_time + pipeline_time
            print("\n[Step 3: Response Generation]")
            print("-" * 50)
            print(result["answer"])
            print("-" * 50)
            print(f"TOTAL END-TO-END LATENCY: {total_time:.2f} ms")
            print(f"  - Classification: {class_time:.2f} ms ({class_time/total_time*100:.1f}%)")
            print(f"  - Pipeline:       {pipeline_time:.2f} ms ({pipeline_time/total_time*100:.1f}%)")
            print("="*70 + "\n")

        except KeyboardInterrupt:
            print("\nExiting session. Goodbye!")
            break
        except Exception as e:
            print(f"\nAn error occurred during query execution: {e}")

if __name__ == "__main__":
    main()
