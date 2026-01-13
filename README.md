# 📖 VerseHidth AI: Quran & Hadith Hub

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green.svg)
![React](https://img.shields.io/badge/Frontend-React-blue.svg)

**VerseHidth AI** is a specialized platform that bridges the gap between the Holy Quran and authentic Hadith literature. It allows users to jump to any Quranic Verse (Ayah) and automatically discover semantically related Hadiths that explain or provide context to that verse.

---

## ✨ Key Features

-   **🔍 Ayah-Hadith Discovery**: Instantly find Hadiths that relate to any specific Quranic Ayah using pre-computed semantic index.
-   **🌍 Multilingual Support**: Access knowledge in **English**, **Urdu**, **Hindi**, and **Hinglish** with high-quality translations.
-   **📝 Hadith Summarization**: Get concise summaries of long Hadith texts (Tafseer) to understand the core message quickly.
-   **🎨 Premium UI/UX**: A beautiful, responsive interface built with React, Framer Motion, and Tailwind CSS, featuring glassmorphism and smooth animations.

---

## 🚀 Tech Stack

### Backend
-   **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (High-performance Python API)
-   **Search Logic**: Pre-calculated Vector embeddings for fast relationship mapping.
-   **Translation**: Google Translator integration.

### Frontend
-   **Framework**: [React.js](https://reactjs.org/)
-   **Styling**: [Tailwind CSS](https://tailwindcss.com/)
-   **Animations**: [Framer Motion](https://www.framer.com/motion/)
-   **Icons**: [Lucide React](https://lucide.dev/)

---

## 🛠️ Installation & Setup

### Prerequisites
-   Python 3.10+
-   Node.js & npm

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/versehidth.git
cd versehidth
```

### 2. Backend Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn main:app --reload
```
*API will be available at `http://127.0.0.1:8000`*

### 3. Frontend Setup
```bash
cd frontend
npm install

# Start the development server
npm start
```
*Frontend will be available at `http://localhost:3000`*

---

## 📂 Project Structure

```text
VERSEHIDTH/
├── main.py              # FastAPI Main Application
├── data/                # Quran/Hadith JSON & Embeddings (.npy)
├── frontend/            # React Application
│   ├── src/
│   │   ├── components/  # Reusable UI Components
│   │   ├── pages/       # Detail, Search
│   │   └── config/      # API Configuration
├── Dockerfile           # Production Deployment Config
└── .env                 # Secrets and Configurations
```

---

## 🐳 Docker Deployment

The project can be fully dockerized for production:

```bash
docker build -t versehidth .
docker run -p 8000:8000 versehidth
```

---

## 🤝 Contributing

Contributions are welcome! Whether it's fixing a bug, adding a new feature, or improving documentation, feel free to open a Pull Request.

---

## 📜 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

<p align="center">
  Built with ❤️ for the Ummah by <b>VerseHidth AI Team</b>
</p>
