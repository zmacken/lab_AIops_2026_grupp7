import re

from backend.constants import DATA_PATH

seen_urls = set()
removed = 0

for file in sorted(DATA_PATH.glob("*.md")):
    text = file.read_text(encoding="utf-8")
    match = re.search(r"^source: (.+)$", text, flags=re.MULTILINE)
    url = match.group(1).strip() if match else None

    if url in seen_urls:
        file.unlink()
        removed += 1
    else:
        seen_urls.add(url)

print(f"Removed {removed} duplicates, {len(list(DATA_PATH.glob('*.md')))} files left.")
