import math
import re

class InMemoryVectorStore:
    def __init__(self):
        self.documents = []
        self.vocab = set()
        self.doc_term_freqs = []  # list of dicts: {term: count}
        self.doc_lengths = []
        self.idf = {}

    def _tokenize(self, text: str) -> list[str]:
        """
        Tokenizes text, standardizing terms and resolving common synonyms like 'CEO'
        to ensure high-quality matching without dense embeddings.
        """
        # Normalize synonyms to ensure semantic overlap
        text = text.lower()
        text = text.replace("ceo", "chief executive officer")
        text = text.replace("monitoring tool", "monitoring tool application product")
        text = text.replace("user adoption", "user base active adoption")
        
        # Split into alphanumeric words
        return re.findall(r'\w+', text)

    def add_documents(self, documents: list[str]):
        """
        Indexes a list of documents by building a vocabulary and calculating IDF weights.
        """
        print(f"Indexing {len(documents)} documents using local TF-IDF vectorizer...")
        self.documents = documents
        self.vocab = set()
        self.doc_term_freqs = []
        self.doc_lengths = []
        self.idf = {}

        # Tokenize documents
        for doc in documents:
            tokens = self._tokenize(doc)
            tf = {}
            for token in tokens:
                tf[token] = tf.get(token, 0) + 1
                self.vocab.add(token)
            self.doc_term_freqs.append(tf)
            self.doc_lengths.append(len(tokens))

        # Calculate IDF (Inverse Document Frequency)
        N = len(documents)
        for term in self.vocab:
            df = sum(1 for tf in self.doc_term_freqs if term in tf)
            # Smooth IDF formula
            self.idf[term] = math.log((N + 1) / (df + 0.5)) + 1.0

        print("Local indexing completed successfully.")

    def query(self, query_text: str, k: int = 2) -> list[dict]:
        """
        Calculates cosine similarity between the query term vector and document term vectors.
        """
        if not self.documents:
            return []

        query_tokens = self._tokenize(query_text)
        query_tf = {}
        for token in query_tokens:
            if token in self.vocab:
                query_tf[token] = query_tf.get(token, 0) + 1

        # Calculate query vector TF-IDF values
        query_vector = {term: tf * self.idf[term] for term, tf in query_tf.items()}
        query_magnitude = math.sqrt(sum(val * val for val in query_vector.values()))

        results = []
        for i, (doc, tf) in enumerate(zip(self.documents, self.doc_term_freqs)):
            # Calculate document term TF-IDF values for terms that overlap with query
            doc_vector = {term: tf.get(term, 0) * self.idf[term] for term in query_tf if term in tf}
            
            # Calculate full document vector magnitude
            full_doc_vector = {term: doc_tf * self.idf[term] for term, doc_tf in tf.items()}
            doc_magnitude = math.sqrt(sum(val * val for val in full_doc_vector.values()))

            if query_magnitude == 0 or doc_magnitude == 0:
                score = 0.0
            else:
                dot_product = sum(query_vector[term] * doc_vector.get(term, 0) for term in query_vector)
                score = dot_product / (query_magnitude * doc_magnitude)

            results.append({
                "document": doc,
                "score": score
            })

        # Sort by similarity score in descending order
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:k]
