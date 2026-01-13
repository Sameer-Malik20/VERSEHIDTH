# merge_hadiths.py (SAFE + ROBUST VERSION)
import os
import json
from glob import glob
from typing import Dict, Any

HADITH_ROOT = "data/hadiths"
OUT_META = "data/hadiths_meta.json"

def try_get(d: Dict[str, Any], keys):
    """Try keys until one works & value is non-empty."""
    for k in keys:
        if k in d and d[k]:
            v = d[k]
            # ensure string where needed
            if isinstance(v, (dict, list)):
                v = json.dumps(v, ensure_ascii=False)
            return str(v)
    return None

def normalize_hadith_object(raw: Dict[str, Any], source_file: str, idx: int):
    """Standardize hadith fields safely."""
    arabic = try_get(raw, ["arabic", "ar", "Arabic", "text_ar", "hadith_ar"])
    english = try_get(raw, ["english", "en", "English", "text_en", "hadith_en",
                            "englishText", "englishNarration"])

    book = try_get(raw, ["book", "collection", "source", "kitab"])
    chapter = try_get(raw, ["chapter", "chapter_title", "bab", "chapter_name", "section_title"])
    hadith_number = try_get(raw, ["hadith_number", "number", "id", "hadith_id", "hadithNo"])

    # build stable ID
    if hadith_number:
        _id = f"{(book or 'unknown').replace(' ', '_')}_{hadith_number}"
    else:
        _id = f"{os.path.basename(source_file)}_{idx}"

    return {
        "id": str(_id),
        "book": book or os.path.basename(source_file),
        "chapter": chapter or "",
        "hadith_number": str(hadith_number) if hadith_number else "",
        "arabic": arabic or "",
        "english": english or "",
        "source_file": source_file
    }

def find_json_files(root):
    """Return all JSON file paths."""
    return glob(os.path.join(root, "**/*.json"), recursive=True)

def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Failed to load {path}: {e}")
        return None

def extract_hadiths_from_data(obj):
    """
    Try to extract hadith entries from various possible JSON structures.
    """
    # Case 1: list of hadiths
    if isinstance(obj, list):
        return obj

    # Case 2: dict with known container keys
    if isinstance(obj, dict):
        for key in ("hadiths", "data", "docs", "items", "results", "rows"):
            if key in obj and isinstance(obj[key], list):
                return obj[key]

        # Case 3: look for any list inside having hadith-like dicts
        for v in obj.values():
            if isinstance(v, list) and v:
                sample = v[0]
                if isinstance(sample, dict):
                    if any(k in sample for k in ("english","arabic","text_en","text_ar","englishText", "hadith_en")):
                        return v

    return []

def main():
    print(f"🔍 Scanning hadith JSON files under: {HADITH_ROOT}")
    files = find_json_files(HADITH_ROOT)
    print(f"📁 Found JSON files: {len(files)}")

    all_hadiths = []
    count = 0

    for file in files:
        data = load_json(file)
        if not data:
            continue

        items = extract_hadiths_from_data(data)

        # If STILL nothing, maybe it's a single hadith object
        if not items:
            if isinstance(data, dict) and any(k in data for k in ("english","arabic","text_en","text_ar")):
                items = [data]

        if not items:
            continue

        for i, raw in enumerate(items):
            if not isinstance(raw, dict):
                continue

            norm = normalize_hadith_object(raw, file, i)

            # Skip empty entries
            if not norm["english"] and not norm["arabic"]:
                continue

            all_hadiths.append(norm)
            count += 1

            if count % 1000 == 0:
                print(f"  ➕ Collected {count} hadiths...")

    print(f"📊 Total hadiths extracted: {len(all_hadiths)}")

    # -------- SAFE DEDUPLICATION --------
    print("🧹 Running safe deduplication...")

    seen = set()
    uniq = []

    for h in all_hadiths:
        book = h.get("book", "") or ""
        if not isinstance(book, str):
            book = str(book)

        num = h.get("hadith_number", "") or ""
        if not isinstance(num, str):
            num = str(num)

        eng = h.get("english", "") or ""
        if not isinstance(eng, str):
            eng = str(eng)

        key = (book.strip(), num.strip(), eng.strip()[:100])  # 100 chars stable key

        if key in seen:
            continue

        seen.add(key)
        uniq.append(h)

    print(f"✨ After dedupe: {len(uniq)}")

    # Save final meta file
    os.makedirs(os.path.dirname(OUT_META), exist_ok=True)
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(uniq, f, ensure_ascii=False, indent=2)

    print(f"💾 Saved merged hadith metadata to: {OUT_META}")

if __name__ == "__main__":
    main()
