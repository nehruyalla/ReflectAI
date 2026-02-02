# Reflect - AI-Powered Journaling Application

Reflect is a local-first, privacy-focused journaling platform that combines a "Zen" writing experience with powerful AI analysis. Designed to help users track their mental state, gain insights, and reflect on their personal journey without compromising data privacy.

[Demo video available on Youtube](https://youtu.be/qiecA-oiESQ)

## Features

*   **Zen Writing Experience**: A distraction-free interface for daily journaling.
*   **AI Integration**: Interact with your journal entries using a local LLM (via LM Studio or compatible APIs). Get personalized feedback, mood analysis, and follow-up questions.
*   **Dynamic Theming**: Choose from 6 different mood-based themes (Calm Blue, Energetic Orange, Growth Green, etc.) and toggle between Light/Dark modes.
*   **Data Visualization**: Visualize your mood trends and keyword frequencies over time.
*   **Local-First Architecture**: All data is stored locally in an SQLite database (`journal.db`). Your thoughts never leave your machine unless you configure them to.
*   **User Profiling**: The AI learns from a personalized user profile to tailor its responses and advice.

## Tech Stack

### Frontend
*   **React**: For building a modular, interactive component-based UI.
*   **Vite**: For extremely fast development server start-up and optimized builds.
*   **Vanilla CSS + Variables**: Implemented a comprehensive theming system using CSS variables (`--primary`, `--bg-dark`) to allow instant, performant theme switching without heavy CSS-in-JS libraries.
*   **Lucide React**: For a consistent, lightweight, and modern icon set.
*   **Recharts**: chosen for its composability and React-native feel to render complex mood and sentiment charts.

### Backend
*   **FastAPI (Python)**: High-performance, async-ready web framework. Perfect for handling concurrent API requests and integrating with Python's rich AI ecosystem.
*   **SQLite**: Serverless, zero-configuration SQL database engine. Ideal for local-first apps, ensuring data portability and simplicity.
*   **OpenAI SDK**: Used as a client interface to communicate with local LLM servers (like LM Studio) or remote APIs, providing flexibility in model choice.
*   **OpenAI Whisper**: Utilized for its state-of-the-art speech recognition capabilities. It allows for accurate, offline-capable voice transcription, ensuring user voice data remains private and is processed efficiently on the local machine.

### AI Engine
*   **Local LLM Integration**: The app is designed to connect to a local inference server (defaulting to `http://localhost:1234/v1`). This ensures complete privacy for sensitive journal entries.

## Setup & Configuration

### Prerequisites
*   **Python 3.12+**
*   **Node.js v20+** & **npm**
*   **uv** (Recommended for fast Python dependency management): `curl -LsSF https://astral.sh/uv/install.sh | sh`

### 1. Installation
Clone the repository and make the startup script executable:
```bash
git clone <repository-url>
cd reflect_v1
chmod +x run.sh
```

### 2. Local AI Setup (LM Studio)
1.  Download and install **[LM Studio](https://lmstudio.ai/)**.
2.  Search for and download a model (Recommended: `Google Gemma 3n 4B` or `Llama 3.2 4B`).
3.  Go to the **Local Server** tab (double-headed arrow icon).
4.  Start the server on port **1234**.
    *   *Note: Ensure "Cross-Origin-Resource-Sharing (CORS)" is enabled in Server Options.*

### 3. Running the App

**Development Mode** (Hot Reload):
Starts both Backend (FastAPI) and Frontend (Vite) in dev mode.
```bash
./run.sh --dev
```
*   Frontend: `http://localhost:5173`
*   Backend: `http://localhost:8000`

**Production Mode**:
Builds the React frontend and serves likely static files via FastAPI.
```bash
./run.sh
```
*   Access App: `http://localhost:8000`

## Folder Structure

```
reflect_v1/
├── backend/                # Python FastAPI Backend
│   ├── ai_engine.py        # AI logic and prompt management
│   ├── db_manager.py       # SQLite database operations
│   ├── main.py             # API Routes and server entry point
│   └── signals.py          # Environmental context signal handlers
├── frontend/               # React Frontend
│   ├── public/             # Static assets (icons, etc.)
│   └── src/
│       ├── components/     # UI Components (Home, Editor, Charts, etc.)
│       ├── context/        # React Context (Theme, User State)
│       └── App.jsx         # Main Routing and Layout
├── journal.db              # Local SQLite Database
├── run.sh                  # Development startup script
└── README.md               # Project Documentation
```

## Future Improvements

*   **Realtime Voice Transcription**: Upgrade the existing implementation to stream and transcribe on-the-fly realtime using WebSockets, leveraging OpenAI Whisper locally for high-accuracy dictation.
*   **AI Response Streaming**: Implement Server-Sent Events (SSE) or WebSockets to stream AI responses character-by-character for a more conversational feel.
*   **AI Mentor Personalities**: Allow users to choose different "Mentors" (e.g., "The Stoic", "The Empathetic Friend", "The Coach") to influence the tone and style of AI responses.
*   **Local Encryption**: Implement at-rest encryption for the SQLite database and local authentication to secure journal data on shared machines.
*   **"Journey Progress Spider Plot**: A multi-axis radar chart visualization tracking key psychological dimensions (Anxiety, Happiness, Focus, Stress, Fulfillment) over time to show holistic progress.
*   **AI Safety Guardrails**: Implement robust input/output filtering and strict persona constraints to ensure the AI remains supportive and non-judgmental, preventing harmful advice particularly in sensitive mental health contexts.
