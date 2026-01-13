import { useState } from "react";
import { generateVerifyLinks } from "./genrateverifylinks";
import API from "../config/api";

export default function HadithCard({ h }) {
  const links = generateVerifyLinks(h.english, h.arabic);
  const [tafseer, setTafseer] = useState(null);
  const [loadingTafseer, setLoadingTafseer] = useState(false);
  const [showTafseer, setShowTafseer] = useState(false);

  // Detect language of hadith text
  const detectLanguage = (text) => {
    // Check for Arabic script
    if (/[\u0600-\u06FF]/.test(text)) return "ar";
    // Check for Hindi/Urdu (Devanagari)
    if (/[\u0900-\u097F]/.test(text)) return "hi";
    // Check for Urdu (Arabic script but different context)
    // Default to English
    return "en";
  };

  const handleTafseer = async () => {
    if (tafseer) {
      setShowTafseer(!showTafseer);
      return;
    }

    setLoadingTafseer(true);
    try {
      const hadithText = h.text || h.english;
      const language = detectLanguage(hadithText);
      
      const response = await fetch(`${API.BASE_URL}/api/tafseer`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          hadith_text: hadithText,
          language: language
        }),
      });

      const data = await response.json();
      setTafseer(data.tafseer);
      setShowTafseer(true);
    } catch (error) {
      console.error("Tafseer error:", error);
      setTafseer("Unable to generate Tafseer. Please try again.");
      setShowTafseer(true);
    } finally {
      setLoadingTafseer(false);
    }
  };

  return (
    <div className="bg-white p-5 rounded-xl shadow">
      
      <div className="text-sm text-slate-500 mb-1">{h.book}</div>

      <div className="font-semibold text-slate-900 leading-relaxed">
        {h.text || h.english}
      </div>

      {h.text && h.text !== h.english && (
        <div className="mt-3 text-slate-500 text-sm leading-relaxed border-l-2 border-slate-200 pl-3 italic">
          Original (EN): {h.english}
        </div>
      )}

      {h.arabic && (
        <div
          className="mt-4 p-3 bg-slate-50 rounded-lg font-serif text-right text-lg"
          style={{ direction: "rtl" }}
        >
          {h.arabic}
        </div>
      )}

      {/* TAFSEER SECTION */}
      {showTafseer && tafseer && (
        <div className="mt-4 p-4 bg-indigo-50 border-l-4 border-indigo-500 rounded-r-lg">
          <h4 className="font-semibold text-indigo-900 mb-2">📖 Tafseer (Summary):</h4>
          <p className="text-indigo-800 leading-relaxed">{tafseer}</p>
        </div>
      )}

      {/* BUTTONS */}
      <div className="mt-4 flex gap-2 flex-wrap">
        <button
          onClick={handleTafseer}
          disabled={loadingTafseer}
          className="px-4 py-2 text-sm rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium"
        >
          {loadingTafseer ? "Loading..." : showTafseer ? "Hide Tafseer" : "📖 Tafseer"}
        </button>
        <button
          onClick={() => navigator.clipboard.writeText(h.english)}
          className="px-3 py-2 text-sm rounded-lg bg-slate-100 hover:bg-slate-200 transition-all"
        >
          Copy
        </button>
      </div>

      {/* VERIFY BUTTONS */}
      <div className="mt-5 border-t pt-4">
        <p className="text-sm font-medium text-slate-700 mb-2">
          Verify this Hadith:
        </p>

        <div className="flex flex-col gap-2 text-sm">

          <a
            href={links.sunnah}
            target="_blank"
            className="text-blue-600 hover:underline"
          >
            🔍 Sunnah.com →
          </a>

          <a
            href={links.sunnah_arabic}
            target="_blank"
            className="text-blue-600 hover:underline"
          >
            🔍 Sunnah.com Arabic →
          </a>
          <a
            href={links.hadees_hub}
            target="_blank"
            className="text-blue-600 hover:underline"
          >
            🕌 HadithHub →
          </a>

          <a
            href={links.google}
            target="_blank"
            className="text-blue-600 hover:underline"
          >
            🌐 Google Search →
          </a>

        </div>
      </div>

    </div>
  );
}
