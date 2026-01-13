import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { Search, MessageSquare } from "lucide-react";

export default function Home() {
  return (
    <div className="relative min-h-screen overflow-hidden bg-gradient-to-br from-slate-100 via-white to-slate-50 p-6">

      {/* Decorative Floating Circles */}
      <motion.div
        initial={{ opacity: 0, scale: 0.7 }}
        animate={{ opacity: 0.15, scale: 1 }}
        transition={{ duration: 2 }}
        className="absolute top-20 left-10 w-40 h-40 bg-indigo-200 rounded-full blur-3xl"
      />
      <motion.div
        initial={{ opacity: 0, scale: 0.7 }}
        animate={{ opacity: 0.15, scale: 1 }}
        transition={{ duration: 2 }}
        className="absolute bottom-10 right-10 w-32 h-32 bg-amber-200 rounded-full blur-3xl"
      />

      {/* Main Heading */}
      <motion.h1
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="text-5xl font-extrabold text-center mt-16 text-slate-800 leading-snug"
      >
        اقْرَأْ — <span className="text-indigo-700">Read</span> in the name of your Lord
      </motion.h1>

      {/* Subtitle */}
      <motion.p
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3, duration: 0.6 }}
        className="text-center mt-4 text-slate-600 max-w-2xl mx-auto text-lg"
      >
        Explore the first revealed verse and discover related Hadith automatically.
      </motion.p>

      {/* First Revelation Card */}
      <motion.div
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4, duration: 0.7 }}
        className="mt-14 max-w-xl mx-auto bg-white/80 backdrop-blur-lg border border-slate-200
                   shadow-xl rounded-2xl p-8 text-center"
      >
        <h2 className="text-2xl font-bold mb-3 text-slate-800">The First Revelation</h2>

        <p className="text-slate-600 mb-6 leading-relaxed">
          Surah Al-Alaq — A profound beginning. Discover the Ayah and authentic connected Hadith.
        </p>

        <Link
          to="/detail/96/1"
          className="inline-block px-6 py-3 bg-slate-900 text-white text-lg rounded-xl shadow hover:bg-slate-800 transition"
        >
          View First Revelation →
        </Link>
      </motion.div>

      {/* Search Section */}
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.5, duration: 0.7 }}
        className="mt-20 text-center"
      >
        <h3 className="text-2xl font-semibold text-slate-800 mb-4">Find Any Verse or Hadith</h3>

        <div className="flex justify-center gap-4">
          <Link
            to="/search"
            className="px-6 py-3 bg-slate-200 text-slate-700 text-lg rounded-xl shadow hover:bg-slate-300 transition flex items-center gap-2"
          >
            <Search size={20} />
            Go to Search
          </Link>

        </div>
      </motion.div>
    </div>
  );
}
