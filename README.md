# 🎙️ AI Debate Partner

[![CI](https://github.com/harshith1432/AI-Debate-Partner/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/AI-Debate-Partner/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

Elevate your rhetoric and sharpen your logic with **AI Debate Partner** — an advanced web platform designed for formal debate practice against state-of-the-art AI models.

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python: 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Framework: Flask](https://img.shields.io/badge/Framework-Flask-lightgrey.svg)

## 🌟 Key Features

- **Dynamic AI Debaters**: Challenge yourself against AI powered by HuggingFace Inference API (`Mistral-7B`, `Zephyr-7B`, `Phi-3`).
- **Flexible Stances**: Choose to argue **For** or **Against** a wide range of topics.
- **Adjustable Difficulty**: Three levels (Beginner, Intermediate, Expert) that scale the AI's rhetorical complexity and argument length.
- **Real-time Fallacy Detection**: The AI coach automatically identifies logical fallacies in your arguments (e.g., Ad Hominem, Strawman, Slippery Slope).
- **Intelligent Scoring**: Receive detailed feedback on Clarity, Logic, Evidence, and Confidence after every turn.
- **Voice Interaction**: Use built-in Speech-to-Text for a natural, hands-free debating experience.
- **Gamification**: Maintain streaks, earn points, and climb the global leaderboard.
- **Admin Dashboard**: Comprehensive tools for managing statistics and system health.

## 🛠️ Tech Stack

- **Backend**: Flask (Python)
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT (JSON Web Tokens) & Bcrypt
- **AI/ML**: HuggingFace Inference API
- **Frontend**: Semantic HTML5, Modern Vanilla CSS, Vanilla JavaScript
- **Deployment**: Gunicorn (Compatible), Alembic (Migrations)

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL
- [HuggingFace API Key](https://huggingface.co/settings/tokens)

### Installation
1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ai-debate-partner.git
   cd ai-debate-partner
   ```

2. **Set up virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   Create a `.env` file in the root directory:
   ```env
   FLASK_APP=run.py
   FLASK_ENV=development
   DATABASE_URL=postgresql://username:password@localhost:5432/debate_db
   SECRET_KEY=your_secret_key
   JWT_SECRET_KEY=your_jwt_secret
   HF_API_KEY=your_huggingface_api_key
   ADMIN_EMAIL=admin@example.com
   ADMIN_PASSWORD=secure_admin_password
   ```

5. **Run the application**:
   ```bash
   python run.py
   ```

## 📖 Documentation

Detailed documentation can be found in the [docs/](docs/) directory:
- [System Architecture](docs/ARCHITECTURE.md)
- [API Reference](docs/API_REFERENCE.md)
- [Installation Guide](docs/INSTALLATION.md)

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
