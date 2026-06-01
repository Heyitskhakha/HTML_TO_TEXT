from pathlib import Path
from bs4 import BeautifulSoup
import re, unicodedata

# --- Config ---
INPUT_DIR  = Path(r"E:\Downloads\Documents\RC8UserManuals_2223_en\en")      # folder with your .html files
OUTPUT_DIR = Path(r"E:\Downloads\Documents\RC8UserManuals_2223_en")
OUTPUT_DIR.mkdir(exist_ok=True)

# Tags to strip entirely (content + tag)
STRIP_TAGS = [
    "script", "style", "noscript",
    "nav", "header", "footer",
    "aside", "form", "button",
    "iframe", "svg", "img",
]

# CSS classes/ids that usually indicate nav/boilerplate
STRIP_SELECTORS = [
    "[class*='nav']", "[class*='menu']", "[class*='sidebar']",
    "[class*='breadcrumb']", "[class*='toc']", "[class*='footer']",
    "[class*='header']", "[id*='nav']", "[id*='menu']",
    "[id*='sidebar']", "[id*='toc']",
]

def clean_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    # Remove boilerplate tags
    for tag in soup(STRIP_TAGS):
        tag.decompose()

    # Remove nav/sidebar elements by selector
    for sel in STRIP_SELECTORS:
        for el in soup.select(sel):
            el.decompose()

    return soup

def extract_text(soup) -> str:
    lines = []

    for el in soup.find_all(True):
        tag = el.name

        # Headings → uppercase with separator
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(tag[1])
            text = el.get_text(" ", strip=True)
            if text:
                lines.append("")
                lines.append(("=" if level == 1 else "-") * 40)
                lines.append(text.upper() if level <= 2 else text)
                lines.append(("=" if level == 1 else "-") * 40)

        # Table rows → pipe-separated
        elif tag == "tr":
            cells = [td.get_text(" ", strip=True)
                     for td in el.find_all(["td", "th"])]
            if cells:
                lines.append(" | ".join(cells))

        # Paragraphs and list items
        elif tag in ("p", "li"):
            text = el.get_text(" ", strip=True)
            prefix = "- " if tag == "li" else ""
            if text:
                lines.append(prefix + text)

        # Code blocks
        elif tag in ("pre", "code"):
            text = el.get_text(strip=False)
            if text.strip():
                lines.append("")
                lines.append("[CODE]")
                lines.append(text.strip())
                lines.append("[/CODE]")

    return "\n".join(lines)

def normalize_text(text: str) -> str:
    # Normalize unicode to ASCII-compatible form
    text = unicodedata.normalize("NFKC", text)
    # Collapse 3+ blank lines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Strip trailing whitespace per line
    text = "\n".join(line.rstrip() for line in text.splitlines())
    return text.strip()

# --- Main ---
html_files = list(INPUT_DIR.glob("*.html"))
print(f"Found {len(html_files)} HTML files")

for html_file in html_files:
    try:
        raw = html_file.read_text(encoding="utf-8", errors="replace")
        soup = clean_html(raw)
        text = extract_text(soup)
        text = normalize_text(text)

        out_path = OUTPUT_DIR / html_file.with_suffix(".txt").name
        out_path.write_text(text, encoding="utf-8")

        kb = len(text.encode()) / 1024
        print(f"  OK  {html_file.name} → {out_path.name} ({kb:.0f} KB)")

    except Exception as e:
        print(f"  ERR {html_file.name}: {e}")

print("Done.")