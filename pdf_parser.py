import pypdf
import re
import os

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts plain text from all pages of a PDF file using pypdf.
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")
        
    print(f"Reading PDF: {pdf_path}...")
    reader = pypdf.PdfReader(pdf_path)
    full_text = []
    
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            full_text.append(text)
            
    extracted = "\n".join(full_text)
    print(f"Extraction completed. Total length: {len(extracted)} characters.")
    return extracted

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Splits text into overlapping character-based chunks, ensuring
    words are not cut in half by adjusting boundaries to space characters.
    """
    # Normalize excessive newlines and spaces for clean retrieval
    text = re.sub(r'\s+', ' ', text).strip()
    
    if len(text) <= chunk_size:
        return [text]
        
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # If we reached the end of the text, take the rest
        if end >= len(text):
            chunks.append(text[start:])
            break
            
        # Look backwards from the end boundary to find a space to split on
        space_idx = text.rfind(' ', start, end)
        
        # Only split on space if it's within a reasonable distance (last 100 characters of chunk)
        # Otherwise, split exactly at the boundary
        if space_idx > start + chunk_size - 100:
            end = space_idx
            
        chunks.append(text[start:end].strip())
        
        # Advance starting point by subtracting overlap
        start = end - overlap
        if start < 0:
            start = 0
            
    print(f"Chunking completed. Created {len(chunks)} chunks.")
    return chunks
