import argparse
import os
import sys
import time
from poc.config import SINGLE_HOP_THRESHOLD
from poc.vector_store import InMemoryVectorStore
from poc.classifier import QueryClassifier
from poc.pipelines import SingleHopPipeline, MultiHopPipeline
from poc.pdf_parser import extract_text_from_pdf, chunk_text

# Define the mock corpus (representing corporate knowledge base)
MOCK_CORPUS = [
    "Acme Corp acquired BetaTech in October 2024 for $50 million.",
    "BetaTech's primary product is a cloud application monitoring tool called BetaCloud.",
    "In Q1 2025, BetaCloud's active user base increased by 40% due to integrations with Acme's enterprise sales platform.",
    "BetaTech's founder and Chief Executive Officer is Dr. Sarah Jenkins.",
    "Acme Corp's Chief Executive Officer is John Doe."
]

# Define test queries for the demo
TEST_QUERIES = [
    {
        "query": "Who is the CEO of Acme Corp?",
        "expected": "single_hop"
    },
    {
        "query": "How did Acme Corp's acquisition of BetaTech affect the user adoption of its cloud monitoring tool?",
        "expected": "multi_hop"
    }
]

def run_default_demo(vector_store, classifier, single_hop_pipeline, multi_hop_pipeline):
    """
    Runs the pre-configured demo showcasing routing decisions and metrics over a controlled dataset.
    """
    print("--- [RUNNING DEFAULT DEMO CORPUS] ---")
    for doc in MOCK_CORPUS:
        print(f"  * {doc}")
    print()
    
    start_index = time.time()
    vector_store.add_documents(MOCK_CORPUS)
    index_time = (time.time() - start_index) * 1000
    print(f"Index time: {index_time:.2f} ms\n")

    print("--- [RUNNING ROUTING TESTS] ---")
    for item in TEST_QUERIES:
        query = item["query"]
        expected_type = item["expected"]
        
        print("\n" + "="*70)
        print(f"QUERY: \"{query}\"")
        print(f"Expected Routing: {expected_type}")
        print("="*70)

        # 1. Classification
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

        # 2. Routing Decision
        print("\n[Step 2: Routing Execution]")
        start_pipeline = time.time()
        
        if complexity == "single_hop" and confidence >= SINGLE_HOP_THRESHOLD:
            print("  * Decision: ROUTING TO SINGLE-HOP PIPELINE (FAST PATH)")
            result = single_hop_pipeline.run(query)
            pipeline_time = (time.time() - start_pipeline) * 1000
            
            # Print trace details
            print("\n[Trace: Single-Hop Pipeline]")
            print("  * Retrieved Context Documents:")
            for doc in result["retrieved_documents"]:
                print(f"    - {doc}")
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
            for doc in result["hop1_documents"]:
                print(f"    - {doc}")
            print(f"  * Step 2.2 (LLM Sub-query Generation):")
            print(f"    - Sub-query: \"{result['sub_query']}\"")
            print("  * Step 2.3 (Hop 2 Retrieval):")
            for doc in result["hop2_documents"]:
                print(f"    - {doc}")
            print("  * Step 2.4 (Synthesized Documents):")
            for doc in result["synthesized_documents"]:
                print(f"    - {doc}")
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


def run_pdf_interactive(pdf_path, vector_store, classifier, single_hop_pipeline, multi_hop_pipeline):
    """
    Parses, chunks, and indexes a PDF file, then starts an interactive chat loop.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file path '{pdf_path}' does not exist.")
        sys.exit(1)
        
    print(f"--- [PDF INGESTION MODE: {pdf_path}] ---")
    try:
        start_time = time.time()
        text = extract_text_from_pdf(pdf_path)
        chunks = chunk_text(text, chunk_size=1000, overlap=200)
        vector_store.add_documents(chunks)
        index_latency = (time.time() - start_time) * 1000
        print(f"PDF indexed successfully in {index_latency:.2f} ms.\n")
    except Exception as e:
        print(f"Failed to load PDF: {e}")
        sys.exit(1)

    print("--- INTERACTIVE SESSION READY ---")
    print("Type your questions below. Type 'exit' or 'quit' to exit.\n")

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

            # 1. Classification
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

            # 2. Routing Decision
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


def main():
    print("==================================================================")
    print("                 QUERY-ADAPTIVE RAG DEMONSTRATION                ")
    print("==================================================================\n")

    # Set up command line argument parsing
    parser = argparse.ArgumentParser(description="Query-Adaptive RAG Pipeline Interface")
    parser.add_argument(
        "--pdf",
        type=str,
        help="Path to a PDF file to run in interactive chat mode. If omitted, runs the default corporate demo."
    )
    args = parser.parse_args()

    # Initialize components
    vector_store = InMemoryVectorStore()
    classifier = QueryClassifier()
    single_hop_pipeline = SingleHopPipeline(vector_store)
    multi_hop_pipeline = MultiHopPipeline(vector_store)

    if args.pdf:
        run_pdf_interactive(args.pdf, vector_store, classifier, single_hop_pipeline, multi_hop_pipeline)
    else:
        run_default_demo(vector_store, classifier, single_hop_pipeline, multi_hop_pipeline)

if __name__ == "__main__":
    main()
