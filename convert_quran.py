# convert_quran.py
import json, os

INPUT = "data/quran/en_original.json"   # ← your original file
OUTPUT = "data/quran/en.json"           # ← backend-ready file

def main():
    if not os.path.exists(INPUT):
        print("❌ Quran input file not found:", INPUT)
        return

    with open(INPUT, "r", encoding="utf-8") as f:
        data = json.load(f)

    final = []

    # Your format: { "1": [{chapter, verse, text}, ...], "2": ... }
    for surah_key, verses in data.items():
        try:
            surah = int(surah_key)
        except:
            continue

        for item in verses:
            ayah = item.get("verse") or item.get("ayah")
            text = item.get("text") or item.get("translation") or ""

            if not ayah or not text:
                continue

            final.append({
                "surah": surah,
                "ayah": int(ayah),
                "text": text
            })

    print("Total ayat converted:", len(final))

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    with open(OUTPUT, "w", encoding="utf-8") as f:
        json.dump(final, f, ensure_ascii=False, indent=2)

    print("✅ Converted Quran saved to:", OUTPUT)

if __name__ == "__main__":
    main()
