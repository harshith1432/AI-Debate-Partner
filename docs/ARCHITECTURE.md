# 🏗️ System Architecture

This document provides a high-level overview of the **AI Debate Partner** system architecture, illustrating how the frontend, backend, and external AI services interact.

## 📊 Component Diagram

The following diagram showing the flow of data across the system:

```mermaid
graph TD
    User((User))
    
    subgraph "Frontend (Browser)"
        UI[Jinja2 Templates / HTML5]
        JS_Debate[debate.js]
        JS_Voice[voice.js]
        JS_Dashboard[dashboard.js]
    end
    
    subgraph "Backend (Flask)"
        BP_Auth[Auth Blueprint]
        BP_Debate[Debate Blueprint]
        BP_Stats[Dashboard/Stats Blueprints]
        BP_Admin[Admin Blueprint]
        AI_Srv[AI Service Layer]
    end
    
    subgraph "External Services"
        HF_API[HuggingFace Inference API]
    end
    
    subgraph "Data Persistence"
        DB[(PostgreSQL)]
    end

    User --> UI
    UI --> JS_Debate
    UI --> JS_Voice
    UI --> JS_Dashboard
    
    JS_Debate --> BP_Debate
    JS_Voice --> BP_Debate
    JS_Dashboard --> BP_Stats
    
    BP_Auth --> DB
    BP_Debate --> DB
    BP_Stats --> DB
    BP_Admin --> DB
    
    BP_Debate --> AI_Srv
    AI_Srv --> HF_API
```

---

## 🏗️ Backend Structure

The backend is built with **Flask 3.0** and follows a modular blueprint-based architecture:

-   **`app/__init__.py`**: The application factory. It initializes extensions (SQLAlchemy, JWT, Bcrypt, CORS) and registers all blueprints.
-   **`app/routes/`**: Contains the route definitions organized by feature:
    -   `auth.py`: User registration, login, and token management.
    -   `debate.py`: Core logic for starting debates, sending arguments, and receiving AI responses.
    -   `dashboard.py`: Endpoint for user profile statistics and debate history.
    -   `leaderboard.py`: Ranking logic based on scores and streaks.
    -   `admin.py`: Privileged access for system-wide performance metrics.
-   **`app/services/`**: The logic layer:
    -   `ai_service.py`: Encapsulates interactions with HuggingFace. Features advanced prompt engineering, retry/fallback mechanisms, and fallacy detection regex patterns.
    -   `streak_service.py`: Manages consecutive daily activity counters.
-   **`app/models/`**: Defines the SQLAlchemy database schema.

---

## 🤖 AI Inference & Logic

The **`ai_service.py`** is the heart of the debating logic. It uses a tiered approach to model selection:

1.  **Primary**: `mistralai/Mistral-7B-Instruct-v0.2` (for high-quality logic).
2.  **Secondary**: `HuggingFaceH4/zephyr-7b-beta` (fallback).
3.  **Tertiary**: `microsoft/Phi-3-mini-4k-instruct` (lightweight fallback).

### Key Features:
-   **Context Management**: Maintains a sliding window of the last 4-8 messages to keep the AI focused.
-   **Prompt Engineering**: Uses specific system instructions based on the selected difficulty level (Beginner/Intermediate/Expert).
-   **Fallacy Detection**: Uses a robust set of regular expressions to scan user input for common logical errors before scoring.
-   **Scoring Heuristics**: If the AI judge fails to return structured JSON, a heuristic fallback calculates scores based on word count, evidentiary keywords ("because", "since"), and numerical usage.

---

## 🗄️ Database Schema

The system uses **PostgreSQL**. Key models include:

-   **`User`**: Core user data and authentication details.
-   **`Debate`**: Tracks individual debate sessions, including topic, stances, and winner status.
-   **`Message`**: Stores every exchange in a debate for history and context.
-   **`Streak`**: Tracks daily user activity to encourage consistency.
-   **`Score`**: Detailed breakdown of user performance metrics per debate turn.

---

## 🎨 Frontend Architecture

The frontend is a **Multi-Page Application (MPA)** using **Flask Jinja2 templates**:

-   **`base.html`**: Defines the global layout, navigation, and common assets.
-   **`static/js/`**:
    -   `debate.js`: Manages the state of the active debate, handles AJAX calls to the backend, and updates the DOM in real-time.
    -   `voice.js`: Integrates the **Web Speech API** for speech-to-text input.
    -   `dashboard.js`: Visualizes user statistics using Chart.js or similar components.
