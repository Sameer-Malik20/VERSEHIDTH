import { Link } from "react-router-dom";
import { Search, BookOpen } from "lucide-react";

export default function Header() {
  return (
    <header className="p-4 bg-white/80 backdrop-blur-md sticky top-0 z-50 border-b border-slate-100 flex items-center justify-between">
      <Link to="/" className="text-xl font-bold flex items-center gap-2 text-slate-800">
        <BookOpen className="text-indigo-600" />
        <span className="hidden md:inline">VerseHidth AI</span>
        <span className="md:hidden">VH AI</span>
      </Link>
      
      <div className="flex items-center gap-2 md:gap-4">
        <Link
          to="/search"
          className="flex items-center gap-2 px-4 py-2 hover:bg-slate-100 text-slate-600 rounded-xl transition-all"
        >
          <Search size={18} />
          <span className="hidden sm:inline font-medium text-sm">Ayah Search</span>
        </Link>
      </div>
    </header>
  );
}
