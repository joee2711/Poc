import re

filepath = r"C:\Users\JOEL\.gemini\antigravity\brain\1aa3f755-a44d-4c28-bac0-6c9ee38196ec\.system_generated\steps\12\content.md"

with open(filepath, "r", encoding="utf-8") as f:
    content = f.read()

# Let's find python code blocks
# We need to handle both html encoded code blocks or markdown code blocks
# Since it is a fetched live HTML converted to markdown, it might have code in <pre> or ```python
# Let's find all occurrences of code blocks

print("--- Markdown code blocks ---")
matches = re.findall(r"```python(.*?)```", content, re.DOTALL)
for i, match in enumerate(matches):
    print(f"Block {i+1}:")
    print(match.strip()[:500])
    print("...\n" if len(match.strip()) > 500 else "\n")

# Let's search for any text containing class or def in pre tags or code blocks if markdown blocks aren't found
print(f"Total markdown blocks found: {len(matches)}")
