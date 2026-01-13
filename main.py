from fastapi import FastAPI, HTTPException
import requests
import os, json, numpy as np, threading, re
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel
from deep_translator import GoogleTranslator
from dotenv import load_dotenv

load_dotenv() # Load variables from .env

# ---------------- PATHS ----------------
DATA_DIR = "data"
HADITH_META = os.path.join(DATA_DIR, "hadiths_meta.json")
HADITH_EMB = os.path.join(DATA_DIR, "hadiths_emb.npy")
QURAN_EMB = os.path.join(DATA_DIR, "quran_emb.npy")
QURAN_INDEX = os.path.join(DATA_DIR, "quran_index.json")

FRONTEND_DIR = "frontend/build"

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load data on startup
    load_store()
    yield

app = FastAPI(title="Quran ↔ Hadith Matcher (Fast, Model-Free)", lifespan=lifespan)

_hadith_meta = None
_hadith_emb = None
_quran_emb = None
_quran_index = None
_translator = GoogleTranslator(source='auto', target='en')
_lock = threading.Lock()

# ---------- CORS ----------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ----------- LOAD DATA ----------
def load_store():
    global _hadith_meta, _hadith_emb, _quran_emb, _quran_index
    with _lock:
        if _hadith_meta is None:
            with open(HADITH_META, "r", encoding="utf-8") as f:
                _hadith_meta = json.load(f)

            _hadith_emb = np.load(HADITH_EMB)

            _quran_emb = np.load(QURAN_EMB)

            with open(QURAN_INDEX, "r", encoding="utf-8") as f:
                _quran_index = json.load(f)

TRANSLATIONS = {
    "en": "en.sahih",
    "hi": "hi.hindi",
    "ur": "ur.jalandhry",
    "hinglish": "hi.hindi", # Use Hindi for Hinglish for now
    "ar": "quran-simple"
}

@app.get("/ayah/{surah}/{ayah}")
def get_ayah(surah: int, ayah: int, lang: str = "en"):
    if lang not in TRANSLATIONS:
        lang = "en"

    data = requests.get(
        f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/{TRANSLATIONS[lang]}"
    ).json()

    if data["status"] != "OK":
        raise HTTPException(404, "Ayah not found")

    return {
        "surah": surah,
        "ayah": ayah,
        "text": data["data"]["text"],
        "lang": lang,
    }


# ---------------- Hadith Matching (FAST, NO MODEL) ----------------
@app.get("/related-hadiths/{surah}/{ayah}")
def related_hadiths(surah: int, ayah: int, lang: str = "en", top_k: int = 10):

    key = f"{surah}:{ayah}"
    if key not in _quran_index:
        raise HTTPException(404, "Ayah embedding missing")

    ayah_idx = _quran_index[key]
    ayah_emb = _quran_emb[ayah_idx]

    # FAST dot-product similarity
    scores = np.dot(_hadith_emb, ayah_emb)

    top_idx = np.argsort(scores)[::-1][:top_k]

    matches = []
    # Initialize translator if needed
    # lang can be: en, hi, ur, hinglish
    translator = None
    target_lang = lang.lower()
    
    # Map 'hinglish' to 'hi' for translation
    if target_lang != "en":
        trans_code = "hi" if target_lang in ["hi", "hinglish"] else target_lang
        print(f"DEBUG: Translating Hadiths to {trans_code} (Requested: {target_lang})")
        try:
            # We recreate it once for all matches in this request
            translator = GoogleTranslator(source='en', target=trans_code)
        except Exception as e:
            print(f"DEBUG: Translator initialization failed: {e}")
            translator = None

    for idx in top_idx:
        h = _hadith_meta[idx]
        english_text = h.get("english") or "(no english text)"
        
        translated_text = english_text
        if translator:
            try:
                # Use cache or just translate
                translated_text = translator.translate(english_text)
                # print(f"DEBUG: Translated Hadith {h['id']} to {trans_code}")
            except Exception as e:
                print(f"DEBUG: Translation failed for hadith {h['id']}: {e}")
                translated_text = english_text

        matches.append({
            "id": h.get("id"),
            "book": h.get("book"),
            "hadith_number": h.get("hadith_number"),
            "english": english_text, 
            "text": translated_text, 
            "arabic": h.get("arabic"),
            "score": float(scores[idx])
        })

    return {
        "surah": surah,
        "ayah": ayah,
        "lang": lang,
        "matches": matches
    }


# ---------------- Tafseer (Summarization) API ----------------
class TafseerRequest(BaseModel):
    hadith_text: str
    language: str = "en"  # Language of the hadith text

def summarize_with_huggingface(text, language="en"):
    """
    Use Hugging Face Inference API for summarization - FREE, UNLIMITED
    Tries multiple free models that work without API key
    """
    # List of free summarization models (no API key needed)
    models = [
        "facebook/bart-large-cnn",
        "google/pegasus-xsum",
        "sshleifer/distilbart-cnn-12-6"
    ]
    
    for model in models:
        try:
            api_url = f"https://api-inference.huggingface.co/models/{model}"
            
            # Prepare payload
            payload = {
                "inputs": text[:1024],  # Limit for free tier
                "parameters": {
                    "max_length": 120,  # Short summary
                    "min_length": 25,
                    "do_sample": False
                }
            }
            
            response = py_requests.post(
                api_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=8
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    summary = result[0].get("summary_text", "")
                    if summary and len(summary) < len(text) * 0.8:
                        return summary.strip()
                elif isinstance(result, dict) and "summary_text" in result:
                    summary = result["summary_text"]
                    if summary and len(summary) < len(text) * 0.8:
                        return summary.strip()
        
        except Exception as e:
            # Try next model
            continue
    
    return None

def extractive_summarize(text, language="en", max_sentences=2):
    """
    Improved extractive summarization using sentence scoring.
    Works offline, no model needed, perfect for 512MB RAM.
    Returns a concise summary, not the full text.
    """
    if not text or len(text.strip()) < 30:
        return text
    
    # Clean text
    text = text.strip()
    original_text = text
    
    # Split into sentences - handle multiple languages
    sentence_endings = r'[.!?।؟]\s+'
    sentences = re.split(sentence_endings, text)
    sentences = [s.strip() for s in sentences if s.strip() and len(s.strip()) > 10]
    
    # If very few sentences, return a shortened version
    if len(sentences) <= 2:
        if len(text) > 200:
            words = text.split()
            summary_words = words[:25]  # First 25 words
            summary = ' '.join(summary_words)
            if summary and not summary[-1] in '.!?।؟':
                summary += '...'
            return summary
        return text
    
    # Remove very short sentences (likely fragments)
    sentences = [s for s in sentences if len(s.split()) >= 5]
    
    if len(sentences) <= max_sentences:
        summary = '. '.join(sentences[:max_sentences])
        if summary and not summary[-1] in '.!?।؟':
            summary += '.'
        # Ensure it's shorter
        if len(summary) >= len(original_text) * 0.85:
            words = original_text.split()
            summary = ' '.join(words[:20]) + '...'
        return summary
    
    # Calculate word frequencies (excluding common stop words)
    stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'was', 'are', 'were', 'be', 'been', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them', 'said', 'says', 'tell', 'told', 'asked'}
    
    words = []
    for sent in sentences:
        words_in_sent = re.findall(r'\b\w+\b', sent.lower())
        words_in_sent = [w for w in words_in_sent if w not in stop_words and len(w) > 2]
        words.extend(words_in_sent)
    
    if not words:
        summary = '. '.join(sentences[:max_sentences])
        if summary and not summary[-1] in '.!?।؟':
            summary += '.'
        return summary
    
    word_freq = Counter(words)
    max_freq = max(word_freq.values()) if word_freq else 1
    
    # Normalize frequencies
    for word in word_freq:
        word_freq[word] = word_freq[word] / max_freq
    
    # Score sentences
    sentence_scores = {}
    for i, sent in enumerate(sentences):
        score = 0
        words_in_sent = re.findall(r'\b\w+\b', sent.lower())
        words_in_sent = [w for w in words_in_sent if w not in stop_words and len(w) > 2]
        
        if not words_in_sent:
            sentence_scores[i] = 0
            continue
        
        # Score based on word frequency
        for word in words_in_sent:
            score += word_freq.get(word, 0)
        
        # Normalize by sentence length
        score = score / len(words_in_sent)
        
        # Bonus for first sentence (often contains main point)
        if i == 0:
            score *= 1.5
        elif i == 1:
            score *= 1.2
        
        # Penalty for very long sentences
        word_count = len(sentences[i].split())
        if word_count > 30:
            score *= 0.8
        
        sentence_scores[i] = score
    
    # Get top sentences
    top_indices = sorted(sentence_scores.items(), key=lambda x: x[1], reverse=True)[:max_sentences]
    top_indices = sorted([idx for idx, _ in top_indices])
    
    # Build summary
    summary_sentences = [sentences[i] for i in top_indices if i < len(sentences)]
    
    if not summary_sentences:
        summary_sentences = sentences[:max_sentences]
    
    summary = '. '.join(summary_sentences)
    
    # Force summary to be shorter - max 40% of original
    if len(summary) >= len(original_text) * 0.4:
        words = original_text.split()
        target_words = max(15, int(len(words) * 0.35))
        summary = ' '.join(words[:target_words])
        summary += '...'
        return summary
    
    # Add period if missing
    if summary and not summary[-1] in '.!?।؟':
        summary += '.'
    
    return summary

@app.post("/api/tafseer")
async def get_tafseer(req: TafseerRequest):
    """
    Get Tafseer (summary) of a hadith in the same language.
    Uses Hugging Face Inference API (FREE, UNLIMITED, NO API KEY) with fallback to extractive summarization.
    """
    try:
        hadith_text = req.hadith_text.strip()
        language = req.language.lower()
        
        if not hadith_text:
            raise HTTPException(400, "Hadith text is required")
        
        # Try Hugging Face API first (free, unlimited, no API key needed)
        summary = None
        if len(hadith_text) > 50:  # Only use API for longer texts
            try:
                summary = summarize_with_huggingface(hadith_text, language)
            except Exception as e:
                print(f"Hugging Face API attempt failed: {e}")
        
        # Fallback to extractive summarization if API fails
        if not summary or len(summary) >= len(hadith_text) * 0.8:
            summary = extractive_summarize(hadith_text, language, max_sentences=2)
        
        # Final validation - ensure summary is shorter
        original_len = len(hadith_text)
        summary_len = len(summary)
        
        # Force summary to be max 40% of original length
        if summary_len > original_len * 0.4:
            words = hadith_text.split()
            target_words = max(15, int(len(words) * 0.35))
            summary = ' '.join(words[:target_words])
            if summary and not summary[-1] in '.!?।؟':
                summary += '...'
        
        # Final check - ensure summary is different from original
        if summary == hadith_text or summary_len >= original_len * 0.9:
            words = hadith_text.split()
            summary = ' '.join(words[:20])
            if summary and not summary[-1] in '.!?।؟':
                summary += '...'
        
        return {
            "original": hadith_text,
            "tafseer": summary,
            "language": language
        }
    
    except Exception as e:
        print(f"Tafseer error: {e}")
        import traceback
        traceback.print_exc()
        # Fallback: return a shortened version
        words = req.hadith_text.split()
        fallback_summary = ' '.join(words[:20]) + '...' if len(words) > 20 else req.hadith_text
        return {
            "original": req.hadith_text,
            "tafseer": fallback_summary,
            "language": req.language,
            "error": "Summarization had issues, showing shortened version"
        }

# -------------------------------------------------------
#  🔥 SERVE REACT FRONTEND
# -------------------------------------------------------

app.mount("/static", StaticFiles(directory=f"{FRONTEND_DIR}/static"), name="static")

@app.get("/{full_path:path}")
def serve_react(full_path: str):
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
