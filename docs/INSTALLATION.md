# ⚙️ Installation & Setup Guide

This guide provides step-by-step instructions to get the **AI Debate Partner** up and running on your local machine or production server.

---

## 📋 Prerequisites

Before starting, ensure you have the following installed:
-   **Python 3.9+**
-   **PostgreSQL** (Local or Managed like Neon/Supabase)
-   **Git**

---

## 🛠️ Step 1: Environment Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/ai-debate-partner.git
    cd ai-debate-partner
    ```

2.  **Create a Virtual Environment**
    It is highly recommended to use a virtual environment to manage dependencies:
    ```bash
    python -m venv venv
    ```

3.  **Activate the Virtual Environment**
    -   **Windows**: `venv\Scripts\activate`
    -   **macOS/Linux**: `source venv/bin/activate`

4.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

---

## 🗄️ Step 2: Database Configuration

1.  **Create a PostgreSQL Database**
    Create a new database named `debate_db` (or any name of your choice).

2.  **Clean up Connection Strings**
    *Note: If you are using a connection string that includes `channel_binding`, the application's `config.py` will automatically clean it up for compatibility with `psycopg2`.*

---

## 🔑 Step 3: Environment Variables

Create a file named **`.env`** in the root directory. This file is ignored by Git to protect your secrets.

```env
# Flask Settings
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your_random_secret_key_here

# Database Settings
DATABASE_URL=postgresql://user:password@localhost:5432/debate_db

# JWT Settings
JWT_SECRET_KEY=your_random_jwt_secret_key_here

# AI Service Settings
HF_API_KEY=your_huggingface_api_token_here

# Admin Credentials (Seed)
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=your_secure_admin_password
```

---

## 🚀 Step 4: Running the Application

### Development Mode
1.  **Initialize the Database**
    The application is configured to automatically call `db.create_all()` and seed the admin user on the first run within the application factory.
    
2.  **Start the Server**
    ```bash
    python run.py
    ```
    The application will be available at `http://localhost:5000`.

### Production Mode
For production, use a WSGI server like **Gunicorn**:
```bash
gunicorn --bind 0.0.0.0:8000 run:app
```

---

## 🧹 Step 5: Database Migrations (Optional)

The project includes **Alembic** support via `requirements.txt`. If you make changes to the models:

1.  **Initialize Migrations**
    ```bash
    flask db init
    ```
2.  **Generate a Migration Script**
    ```bash
    flask db migrate -m "Added new column to user table"
    ```
3.  **Apply Migrations**
    ```bash
    flask db upgrade
    ```

---

## ❓ Troubleshooting

-   **HuggingFace API Key**: Ensure your token has "Read" access to models.
-   **DB Connection Error**: If you see "SSL mode" issues, ensure your PostgreSQL server supports SSL or adjust `SQLALCHEMY_ENGINE_OPTIONS` in `config.py`.
-   **Model Loading**: The first AI call might take 20-30 seconds as HuggingFace loads the model into its inference cache.
