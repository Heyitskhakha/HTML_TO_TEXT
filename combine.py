from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

# --- Config ---
INPUT_DIR   = Path(r"E:\Downloads\RC9UserManuals_1140_en")   # your converted .txt files
OUTPUT_DIR  = Path(r"E:\Downloads\RC9UserManuals_1140_en\COMBINED")
FILES_PER_BATCH = 100

NUM_WORKERS = min(8, (os.cpu_count() or 4) * 2)

OUTPUT_DIR.mkdir(exist_ok=True)

SEPARATOR = "\n\n" + "=" * 60 + "\n"

def read_file(txt_file: Path) -> tuple[Path, str]:
    return txt_file, txt_file.read_text(encoding="utf-8", errors="replace")

def build_batch(batch_num: int, files: list[Path], contents: dict) -> Path:
    parts = []
    for f in files:
        header = f"SOURCE: {f.stem}\n" + "-" * 40
        parts.append(header + "\n" + contents[f])

    combined = SEPARATOR.join(parts)
    out_path = OUTPUT_DIR / f"batch_{batch_num:02d}.txt"
    out_path.write_text(combined, encoding="utf-8")
    return out_path

# --- Read all files concurrently ---
txt_files = sorted(INPUT_DIR.glob("*.txt"))
total = len(txt_files)

if not total:
    print("No .txt files found in", INPUT_DIR)
    raise SystemExit

print(f"Found {total} files → {((total - 1) // FILES_PER_BATCH) + 1} batch(es)\n")

contents = {}
with ThreadPoolExecutor(max_workers=NUM_WORKERS) as ex:
    futures = {ex.submit(read_file, f): f for f in txt_files}
    for future in as_completed(futures):
        path, text = future.result()
        contents[path] = text
        print(f"  read  {path.name}")

# --- Build batches ---
print()
batches = [txt_files[i:i + FILES_PER_BATCH]
           for i in range(0, total, FILES_PER_BATCH)]

for i, batch_files in enumerate(batches, start=1):
    out_path = build_batch(i, batch_files, contents)
    kb = out_path.stat().st_size / 1024
    print(f"  batch_{i:02d}.txt  ({len(batch_files)} files, {kb:.0f} KB)")

print(f"\nDone. Upload the {len(batches)} file(s) from '{OUTPUT_DIR}/' to NotebookLM.")