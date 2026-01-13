export function generateVerifyLinks(english, arabic) {
  const clean = (text) => {
    if (!text) return "";
    return text.split(" ").slice(0, 50).join("+");
  };

  const q = clean(english);
  const qAr = arabic ? clean(arabic) : q;

  return {
    sunnah: `https://sunnah.com/search?q=${q}`,
    google: `https://www.google.com/search?q=${q}+hadith`,
    sunnah_arabic: `https://sunnah.com/search?q=${qAr}`,
    hadees_hub: `https://www.hadithhub.com/search?q=${q}`,
  };
}
