# generate_embeddings.py (FULL DEBUG MODE)
import json, os, time, psutil
import numpy as np
from sentence_transformers import SentenceTransformer
from tqdm import tqdm

META_IN = "data/hadiths_meta.json"
EMB_OUT = "data/hadiths_emb.npy"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
BATCH_SIZE = 128

def choose_text(h):
    text = (h.get("english") or "").strip()
    if text:
        return text
    return (h.get("arabic") or "").strip()

def mem():
    """Return memory usage string."""
    p = psutil.Process(os.getpid())
    return f"{p.memory_info().rss / 1024 / 1024:.2f} MB"

def main():
    print("=" * 60)
    print("🔍 Starting Embedding Generator (DEBUG MODE)")
    print("=" * 60)

    if not os.path.exists(META_IN):
        print(f"❌ Missing meta file: {META_IN}")
        return

    print(f"📥 Loading hadith metadata from: {META_IN}")
    with open(META_IN, "r", encoding="utf-8") as f:
        hadiths = json.load(f)

    print(f"📊 Total hadiths to embed: {len(hadiths)}")
    texts = []
    for h in hadiths:
        txt = choose_text(h)
        if not txt:
            txt = "(no text)"
        texts.append(txt)

    print(f"📄 Example text sample: {texts[0][:150]}...")
    print(f"💾 Current RAM usage: {mem()}")
    print("-" * 60)

    # Load model with debug log
    print(f"⏳ Loading sentence transformer model: {MODEL_NAME}")
    start_load = time.time()
    model = SentenceTransformer(MODEL_NAME)
    print(f"✅ Model loaded in {time.time() - start_load:.2f} sec")
    print(f"💾 RAM now: {mem()}")
    print("-" * 60)

    total_batches = (len(texts) + BATCH_SIZE - 1) // BATCH_SIZE
    print(f"🔢 Total Batches: {total_batches}")
    print(f"📦 Batch Size: {BATCH_SIZE}")
    print("=" * 60)

    all_embs = []
    start_all = time.time()

    for batch_i in tqdm(range(0, len(texts), BATCH_SIZE), desc="🔨 Embedding batches"):
        batch = texts[batch_i:batch_i + BATCH_SIZE]

        b_start = time.time()
        emb = model.encode(
            batch,
            show_progress_bar=False,
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        b_end = time.time()

        all_embs.append(emb)

        print(
            f"🟢 Batch {batch_i//BATCH_SIZE + 1}/{total_batches}"
            f" | Size: {len(batch)}"
            f" | Time: {b_end - b_start:.2f}s"
            f" | RAM: {mem()}"
        )

    print("=" * 60)
    print("📦 Stacking embeddings into final array...")

    embs = np.vstack(all_embs).astype(np.float32)
    print(f"📐 Final Embeddings Shape: {embs.shape}")
    print(f"💾 RAM before saving: {mem()}")

    os.makedirs(os.path.dirname(EMB_OUT), exist_ok=True)
    np.save(EMB_OUT, embs)

    print(f"💾 Saved embeddings to: {EMB_OUT}")
    print(f"⏱ Total embedding time: {time.time() - start_all:.2f} sec")
    print("=" * 60)
    print("🎉 DONE — You can now run the FastAPI server.")

if __name__ == "__main__":
    import psutil  # ensure psutil available
    main()
