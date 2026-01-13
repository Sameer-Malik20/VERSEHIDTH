import json
import os

META_IN = "data/hadiths_meta.json"
META_OUT = "data/hadiths_meta_clean.json"

def fix_english(e):
    if not e:
        return ""

    # If english is JSON-stringified, try to decode
    try:
        parsed = json.loads(e)
        if isinstance(parsed, dict):
            narrator = parsed.get("narrator", "")
            text = parsed.get("text", "")

            # Merge narrations nicely
            combined = ""
            if narrator:
                combined += narrator.strip()
            if text:
                if combined:
                    combined += " "
                combined += text.strip()

            return combined.strip()

        # If parsed thing is list or something else
        return str(parsed)

    except:
        # Already plain text
        return e.strip()


def main():
    if not os.path.exists(META_IN):
        print("❌ File not found:", META_IN)
        return

    with open(META_IN, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("Fixing english fields for", len(data), "hadiths...")

    cleaned = []
    for h in data:
        h["english"] = fix_english(h.get("english", ""))
        cleaned.append(h)

    with open(META_OUT, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, ensure_ascii=False, indent=2)

    print("✅ Clean file saved to:", META_OUT)
    print("⚠️ Now regenerate embeddings using cleaned file:")
    print("   1) Move hadiths_meta_clean.json -> hadiths_meta.json")
    print("   2) python generate_embeddings.py")

if __name__ == "__main__":
    main()
