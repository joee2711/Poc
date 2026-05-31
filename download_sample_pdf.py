import requests

# A standard sample PDF from W3C or other educational sources
url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
output_path = r"e:\code\POC\sample.pdf"

print(f"Downloading sample PDF from {url}...")
try:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    with open(output_path, "wb") as f:
        f.write(response.content)
    print(f"Sample PDF downloaded successfully to: {output_path}")
except Exception as e:
    print(f"Failed to download sample PDF: {e}")
