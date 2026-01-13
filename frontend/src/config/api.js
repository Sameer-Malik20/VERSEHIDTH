const API = {
  BASE_URL: "http://127.0.0.1:8000", // change here when deploying


// Quran
AYAH: (surah, ayah, lang = "ur") => `/ayah/${surah}/${ayah}?lang=${lang}`,


// Related Hadith
HADITH: (surah, ayah, lang = "ur") => `/related-hadiths/${surah}/${ayah}?lang=${lang}`,

// Tafseer (Summarization)
TAFSEER: "/api/tafseer",

// ZeroGPT API
ZEROGPT: "/api/zerogpt",

// Summarize with ZeroGPT
SUMMARIZE_WITH_ZEROGPT: "/api/summarize-with-zerogpt"
};


export default API;