filepath = r"C:\Users\JOEL\.gemini\antigravity\brain\1aa3f755-a44d-4c28-bac0-6c9ee38196ec\.system_generated\steps\12\content.md"

with open(filepath, "r", encoding="utf-8") as f:
    lines = f.readlines()

start = 350
end = min(680, len(lines))

for i in range(start, end):
    line = lines[i].strip()
    if line:
        # Check if line is too long, truncate it
        if len(line) > 120:
            print(f"{i+1:3d}: {line[:120]}... [truncated]")
        else:
            print(f"{i+1:3d}: {line}")
