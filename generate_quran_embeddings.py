import json
import numpy as np
from sentence_transformers import SentenceTransformer

QURAN_FILE = "data/quran/en.json"
OUT_EMB = "data/quran_emb.npy"
OUT_INDEX = "data/quran_index.json"

print("Loading model...")
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

print("Loading Quran...")
with open(QURAN_FILE, "r", encoding="utf-8") as f:
    quran_list = json.load(f)

# Quran is LIST format:
# [
#   {"surah": 1, "ayah": 1, "text": "..."},
#   {"surah": 1, "ayah": 2, "text": "..."},
#   ...
# ]

embeddings = []
index_map = {}
i = 0

print("Generating embeddings...")

for entry in quran_list:
    surah = str(entry["surah"])
    ayah = str(entry["ayah"])
    text = entry["text"]

    emb = model.encode(text)

    embeddings.append(emb)
    index_map[f"{surah}:{ayah}"] = i
    i += 1

embeddings = np.array(embeddings, dtype=np.float32)

print("Saving embeddings...")
np.save(OUT_EMB, embeddings)

print("Saving index...")
with open(OUT_INDEX, "w", encoding="utf-8") as f:
    json.dump(index_map, f, indent=2)

print("DONE → quran_emb.npy + quran_index.json generated!")
