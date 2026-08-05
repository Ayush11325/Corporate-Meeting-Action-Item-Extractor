# 🎙️ Corporate Meeting Action Item Extractor
> **An NLP-Powered Meeting Intelligence System with Voice Narrator & AI Assistant**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![spaCy](https://img.shields.io/badge/spaCy-NLP-09A3D5?style=for-the-badge&logo=spacy&logoColor=white)](https://spacy.io/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-green.style=for-the-badge)](LICENSE)

---

## 🌟 Overview

**Corporate Meeting Action Item Extractor** is an end-to-end NLP web application designed to eliminate manual note-taking during corporate discussions. It automatically analyzes unstructured meeting transcripts, identifies action items, assigns responsibilities (owners/assignees), and detects strict deadlines.

Equipped with an **AI Voice Narrator**, **Microphone Input**, **Multi-voice Support**, and a **"Talk to Meeting" Chatbot**, it transforms plain transcripts into structured, actionable business intelligence.

---

## ✨ Key Features

- 🧠 **NLP Action Item Extraction:** Powered by **spaCy NER** and custom linguistic fallback rules to detect custom/Indian names and deadlines (`will`, `must`, `should`, `needs to`).
- 🎙️ **Dual-Voice Audio Engine (Text-to-Speech):**
  - **Male Voice (Task Reader):** Reads out extracted work orders clearly upon request.
  - **Female Voice (AI Assistant):** Interacts as a smart assistant during Q&A sessions.
- 🗣️ **Continuous Speech-to-Text:** Live mic integration for real-time transcript input via Web Speech API.
- 💬 **Interactive Meeting Chatbot:** Ask questions like *"What tasks are assigned to Amit?"* or *"What is Rahul's deadline?"* for instant contextual answers.
- 📄 **Multi-Format Export:** Export finalized Minutes of Meeting (MoM) into clean **PDF Reports** (via ReportLab) or **Excel Worksheets** (via Pandas).
- 🗑️ **Bulk Log Management:** Select multiple historical records to clean up database entries seamlessly.

---

## 🏗️ System Architecture

```text
  [ User Input / Voice / MP3 ]
               │
               ▼
     +-------------------+
     |   Flask Backend   |
     +-------------------+
               │
       +-------+-------+
       │               │
       ▼               ▼
  [ spaCy NER ]  [ SQLite DB ]
       │               │
       +-------+-------+
               │
               ▼
[ Action Matrix + PDF/Excel Generation + Dual Voice Engine ]
🚀 Tech Stack
Backend: Python, Flask, Flask-SQLAlchemy, Pandas, ReportLab

NLP & Speech: spaCy (en_core_web_sm), Web Speech API (STT & TTS Engine)

Frontend: HTML5, Modern CSS3 (Glassmorphism UI), JavaScript (ES6+), FontAwesome

Database: SQLite3

🛠️ Installation & Setup
1. Clone the repository:

Bash
git clone [https://github.com/your-username/Corporate-Meeting-Action-Extractor.git](https://github.com/your-username/Corporate-Meeting-Action-Extractor.git)
cd Corporate-Meeting-Action-Extractor

2. Create and activate a virtual environment:

Bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
3. Install dependencies:

Bash
pip install -r requirements.txt
4. Download spaCy language model:

Bash
python -m spacy download en_core_web_sm
5. Run the Flask application:

Bash
python app.py
6. Open your browser and navigate to http://127.0.0.1:5000/.

📁 Folder Structure
Plaintext
Meeting_NLP_Project/
│
├── app.py                # Main Flask Application & API Routes
├── requirements.txt      # Python Project Dependencies
├── .gitignore            # Git Ignored Files
├── README.md             # Project Documentation
└── templates/
    └── index.html        # Glassmorphism Frontend UI & JS Logic
🧑‍💻 Author
Ayush Kumar

MCA (AI & ML) Student | Developer

B.CA Graduate (2022–2025)

📜 License
This project is open-source and available under the MIT License.