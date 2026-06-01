from pathlib import Path

for f in sorted(Path(r"E:\Downloads\Documents\RC8UserManuals_2223_en\combined text").glob("*.txt")):
    kb = f.stat().st_size / 1024
    text = f.read_text(encoding="utf-8", errors="replace").strip()
    status = []
    if kb > 500:     status.append("⚠ too large")
    if not text:     status.append("⚠ empty")
    flag = "  ".join(status) if status else "✓"
    print(f"{f.name}: {kb:.0f} KB  {flag}")