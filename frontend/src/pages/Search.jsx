import React, { useState } from "react";
import { Search as SearchIcon } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";

export default function Search() {
  const [surah, setSurah] = useState(1);
  const [ayah, setAyah] = useState(1);
  const [lang, setLang] = useState("en");
  const navigate = useNavigate();
  const surahs = Array.from({ length: 114 }, (_, i) => i + 1);

  const languages = [
    { code: "en", name: "English" },
    { code: "hi", name: "Hindi" },
    { code: "ur", name: "Urdu" },
    { code: "hinglish", name: "Hinglish" },
  ];

  function go() {
    if (ayah < 1) return;
    navigate(`/detail/${surah}/${ayah}?lang=${lang}`);
  }

  return (
    <div className="relative min-h-screen bg-gradient-to-br from-slate-100 to-white p-6">

      {/* Soft Decorative Circles */}
      <motion.div
        initial={{ opacity: 0, scale: 0.7 }}
        animate={{ opacity: 0.15, scale: 1 }}
        className="absolute top-20 left-12 w-40 h-40 bg-indigo-200 rounded-full blur-3xl"
      />
      <motion.div
        initial={{ opacity: 0, scale: 0.7 }}
        animate={{ opacity: 0.15, scale: 1 }}
        className="absolute bottom-20 right-12 w-32 h-32 bg-amber-200 rounded-full blur-3xl"
      />

      {/* Title */}
      <motion.h1
        initial={{ opacity: 0, y: -15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="text-4xl font-bold text-center mt-10 text-slate-800"
      >
        Search Qur'an Ayah
      </motion.h1>

      <p className="text-center text-slate-600 mt-2">
        Quickly jump to any Surah & Ayah with ease.
      </p>

      {/* Form Card */}
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.2, duration: 0.5 }}
        className="max-w-xl mx-auto bg-white/80 backdrop-blur-lg border border-slate-200
                   shadow-xl rounded-2xl p-8 mt-10 space-y-6"
      >
        {/* Surah Select */}
        <div>
          <label className="font-medium text-slate-700">Surah</label>
          <select
            value={surah}
            onChange={(e) => setSurah(Number(e.target.value))}
            className="w-full mt-2 p-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-indigo-400 focus:border-indigo-400 outline-none transition"
          >
            {surahs.map((s) => (
              <option key={s} value={s}>{`Surah ${s}`}</option>
            ))}
          </select>
        </div>

        {/* Ayah Input */}
        <div>
          <label className="font-medium text-slate-700">Ayah</label>
          <input
            type="number"
            min={1}
            value={ayah}
            onChange={(e) => setAyah(Number(e.target.value))}
            className="w-full mt-2 p-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-indigo-400 focus:border-indigo-400 outline-none transition"
          />
        </div>

        {/* Language Select */}
        <div>
          <label className="font-medium text-slate-700">Display Language (for Hadith)</label>
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value)}
            className="w-full mt-2 p-3 rounded-xl border border-slate-300 focus:ring-2 focus:ring-indigo-400 focus:border-indigo-400 outline-none transition"
          >
            {languages.map((l) => (
              <option key={l.code} value={l.code}>{l.name}</option>
            ))}
          </select>
        </div>

        {/* Search Button */}
        <motion.button
          whileTap={{ scale: 0.97 }}
          onClick={go}
          className="w-full flex items-center justify-center gap-2 py-3 bg-slate-900 
                     text-white text-lg rounded-xl shadow hover:bg-slate-800 transition"
        >
          <SearchIcon size={18} /> Search
        </motion.button>
      </motion.div>
    </div>
  );
}
