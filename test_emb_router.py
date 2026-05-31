import requests

HF_TOKEN = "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"
url = "https://router.huggingface.co/v1/embeddings"
headers = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}

# Let's try standard embedding models
models = [
    "BAAI/bge-small-en-v1.5",
    "sentence-transformers/all-MiniLM-L6-v2"
]

for model in models:
    payload = {
        "input": "Hello world",
        "model": model
    }
    print(f"Testing model {model}...")
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            embedding = data['data'][0]['embedding']
            print(f"Success! Embedding dimension: {len(embedding)}")
            break
        else:
            print("Response:", response.text)
    except Exception as e:
        print(f"Failed: {e}")
