import requests

# Hugging Face Access Token
HF_TOKEN = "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"

# API endpoint and headers
url = "https://router.huggingface.co/v1/chat/completions"
headers = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}

# Request payload matching the curl command
payload = {
    "messages": [
        {
            "role": "user",
            "content": "What is the capital of France?"
        }
    ],
    "model": "deepseek-ai/DeepSeek-V4-Pro:novita",
    "stream": False
}

def main():
    print(f"Sending request to {url} using model '{payload['model']}'...")
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        # Parse JSON response
        result = response.json()
        
        print("\n--- Response ---")
        if 'choices' in result and len(result['choices']) > 0:
            content = result['choices'][0]['message']['content']
            print(content)
        else:
            print("Unexpected response format:")
            print(result)
            
    except requests.exceptions.HTTPError as http_err:
        print(f"\nHTTP error occurred: {http_err}")
        print("Details:", response.text)
    except Exception as err:
        print(f"\nAn error occurred: {err}")

if __name__ == "__main__":
    main()
