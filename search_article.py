import re

filepath = r"C:\Users\JOEL\.gemini\antigravity\brain\1aa3f755-a44d-4c28-bac0-6c9ee38196ec\.system_generated\steps\12\content.md"

with open(filepath, "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    # Check for headers or code block starts
    stripped = line.strip()
    if stripped.startswith("##") or stripped.startswith("# ") or "```python" in stripped:
        print(f"Line {i+1:3d}: {stripped[:100]}")
