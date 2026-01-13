import React, { useEffect, useState } from "react";
import { useParams, useLocation } from "react-router-dom";
import HadithCard from "../components/HadithCard";
import API from "../config/api";

export default function Detail() {
  const { surah, ayah } = useParams();
  const location = useLocation();
  const queryParams = new URLSearchParams(location.search);
  const lang = queryParams.get("lang") || "en";

  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function load() {
      setLoading(true);
      setError(null);
      try {
        const resA = await fetch(`${API.BASE_URL}${API.AYAH(surah, ayah, lang)}`);
        const resH = await fetch(`${API.BASE_URL}${API.HADITH(surah, ayah, lang)}`);
        
        if (!resA.ok || !resH.ok) {
           throw new Error("Ayah not found or invalid data.");
        }

        const a = await resA.json();
        const h = await resH.json();

        setData({ ayah: a, hadiths: h.matches });
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [surah, ayah, lang]);

  // 🔥 SKELETON COMPONENT (Shimmer Loader)
  const Skeleton = () => (
    <div className="animate-pulse space-y-4">
      <div className="h-6 bg-gray-300/50 rounded w-1/3"></div>
      <div className="h-32 bg-gray-300/50 rounded"></div>

      <div className="h-6 bg-gray-300/50 rounded w-1/4 mt-6"></div>

      {[1, 2, 3].map((i) => (
        <div key={i} className="h-20 bg-gray-300/50 rounded-lg"></div>
      ))}
    </div>
  );

  if (loading) return <div className="p-6 max-w-4xl mx-auto"><Skeleton /></div>;

  if (error) {
    return (
      <div className="p-6 max-w-4xl mx-auto text-center mt-20">
        <div className="bg-red-50 text-red-600 p-6 rounded-2xl border border-red-100 shadow-sm">
           <h2 className="text-2xl font-bold mb-2">Error 404</h2>
           <p className="text-lg">{error}</p>
           <p className="mt-4 text-sm text-red-400">
             (Tip: Surah {surah} does not have an Ayah {ayah}. Please check the numbers.)
           </p>
           <button 
             onClick={() => window.history.back()}
             className="mt-6 px-6 py-2 bg-red-600 text-white rounded-xl shadow-md hover:bg-red-700 transition"
           >
             Go Back
           </button>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6 max-w-4xl mx-auto">
      {/* TITLE */}
      <h2 className="text-3xl font-bold tracking-tight text-gray-800">
        Surah <span className="text-indigo-600">{surah}</span>, Ayah{" "}
        <span className="text-indigo-600">{ayah}</span>
      </h2>

      {/* AYAH CARD */}
      <div className="mt-4 p-6 bg-white rounded-xl shadow-md border border-gray-100">
        <p className="text-2xl font-serif leading-relaxed text-gray-900">
          {data.ayah.text}
        </p>
      </div>

      {/* HADITH TITLE */}
      <h3 className="text-2xl font-semibold mt-10 mb-5 text-gray-800">
        Related Hadiths
      </h3>

      {/* HADITH CARDS */}
      <div className="space-y-4">
        {data.hadiths.map((h, i) => (
          <HadithCard key={i} h={h} />
        ))}
      </div>
    </div>
  );
}
