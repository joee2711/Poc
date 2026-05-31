import re

filepath = r"C:\Users\JOEL\.gemini\antigravity\brain\1aa3f755-a44d-4c28-bac0-6c9ee38196ec\.system_generated\steps\12\content.md"

with open(filepath, "r", encoding="utf-8") as f:
    html = f.read()

# Let's clean the HTML/Markdown
# Remove styles
html = re.sub(r"<style.*?>.*?</style>", "", html, flags=re.DOTALL)
# Remove scripts
html = re.sub(r"<script.*?>.*?</script>", "", html, flags=re.DOTALL)

# Convert some HTML entities to readable characters
html = html.replace("&#8220;", '"').replace("&#8221;", '"')
html = html.replace("&#8217;", "'").replace("&#8211;", "-")
html = html.replace("<em>", "*").replace("</em>", "*")
html = html.replace("<strong>", "**").replace("</strong>", "**")
html = html.replace("<p>", "").replace("</p>", "\n\n")
html = html.replace("<br />", "\n")
html = html.replace("<code>", "`").replace("</code>", "`")
html = html.replace("<h3>", "### ").replace("</h3>", "\n")
html = html.replace("<h2>", "## ").replace("</h2>", "\n")
html = html.replace("<h1>", "# ").replace("</h1>", "\n")

# Strip remaining HTML tags (leaving the text inside)
clean_text = re.sub(r"<[^>]+>", "", html)

# Output file
output_path = r"e:\code\POC\article_text.txt"
with open(output_path, "w", encoding="utf-8") as out:
    out.write(clean_text)

print(f"Cleaned text written to {output_path}")
