# precompute_hadiths.py
import os, json, time, math, requests
from sentence_transformers import SentenceTransformer
import numpy as np
from tqdm import tqdm

DATA_DIR = "./data"
os.makedirs(DATA_DIR, exist_ok=True)
META_OUT = os.path.join(DATA_DIR, "hadiths_meta.json")
EMB_OUT = os.path.join(DATA_DIR, "hadiths_emb.npy")

MODEL_NAME = "sentence-transformers/all-mpnet-base-v2"
HADITH_API_BASE = "https://hadithapi.com/api/hadiths"

# robust field extractor for different API shapes
def extract_english_text(item):
    # try common fields in order of preference
    for key in ("englishText", "englishNarration", "english_narration", "text_en", "text", "english"):
        if key in item and item[key]:
            return item[key]
    # some APIs embed english inside 'english' or 'translations'
    if "translations" in item and isinstance(item["translations"], list) and len(item["translations"])>0:
        for t in item["translations"]:
            if isinstance(t, dict) and t.get("language","").lower().startswith("en"):
                return t.get("text") or t.get("translation")
    return ""

def fetch_all_hadiths(per_page=1000, max_pages=None):
    """
    Fetch all hadiths from hadithapi.com with pagination.
    per_page default 1000 (if API supports), falls back if smaller.
    """
    all_items = []
    page = 1
    while True:
        params = {"per_page": per_page, "page": page}
        try:
            resp = requests.get(HADITH_API_BASE, params=params, timeout=20)
        except Exception as e:
            print("Network error while fetching hadiths:", e)
            break

        if resp.status_code != 200:
            print("Hadith API returned status", resp.status_code, "stopping.")
            break

        data = resp.json()
        # try to find list in common shapes
        items = None
        if isinstance(data, list):
            items = data
        elif isinstance(data, dict):
            # possible keys: data, results, hadiths
            for k in ("data","results","hadiths","items"):
                if k in data and isinstance(data[k], list):
                    items = data[k]
                    break
            # some endpoints return embedded under "docs"
            if items is None:
                for k in ("docs","rows"):
                    if k in data and isinstance(data[k], list):
                        items = data[k]
                        break

        if items is None:
            print("Could not parse hadith API response structure on page", page)
            break

        if not items:
            print("No more items at page", page)
            break

        for it in items:
            text_en = extract_english_text(it).strip()
            # skip hadiths with no english text
            if not text_en:
                continue
            meta = {
                "id": it.get("id") or it.get("_id") or it.get("hadith_id"),
                "collection": it.get("collection") or it.get("source") or it.get("book") or "",
                "book": it.get("book") or it.get("chapter") or it.get("kitab"),
                "hadith_number": it.get("hadith_number") or it.get("number"),
                "text_en": text_en
            }
            all_items.append(meta)

        print(f"Fetched page {page} ({len(items)} items). Total collected:", len(all_items))
        page += 1
        if max_pages and page > max_pages:
            break
        time.sleep(0.2)  # be polite; adjust if API allows faster

    return all_items

def compute_and_store_embeddings(hadiths, model_name=MODEL_NAME):
    print("Loading model:", model_name)
    model = SentenceTransformer(model_name)
    texts = [h["text_en"] for h in hadiths]
    print("Computing embeddings for", len(texts), "hadiths...")
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True, normalize_embeddings=True)
    print("Saving metadata to", META_OUT)
    with open(META_OUT, "w", encoding="utf-8") as f:
        json.dump(hadiths, f, ensure_ascii=False, indent=2)
    print("Saving embeddings to", EMB_OUT)
    np.save(EMB_OUT, embeddings.astype(np.float32))
    print("Done. Saved", len(hadiths), "hadiths.")

def main():
    print("Fetching all hadiths from hadithapi.com (all collections). This may take a few minutes...")
    hadiths = fetch_all_hadiths(per_page=1000, max_pages=None)
    print("Total hadiths collected (english available):", len(hadiths))
    if not hadiths:
        print("No hadiths collected. Exiting.")
        return
    compute_and_store_embeddings(hadiths)

if __name__ == "__main__":
    main()
