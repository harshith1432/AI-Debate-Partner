# 🔌 API Reference

This document outlines the RESTful API endpoints provided by the **AI Debate Partner** backend. All API requests should include the `Content-Type: application/json` header unless otherwise specified.

---

## 🔐 Authentication (`/api/auth`)

### Register
- **URL**: `/register`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepassword"
  }
  ```
- **Success Response**: `201 Created` with JWT token and user object.

### Login
- **URL**: `/login`
- **Method**: `POST`
- **Body**:
  ```json
  {
    "email": "john@example.com",
    "password": "securepassword"
  }
  ```
- **Success Response**: `200 OK` with JWT token.

### Get Current User
- **URL**: `/me`
- **Method**: `GET`
- **Auth**: Required (JWT)
- **Success Response**: `200 OK` with user profile and basic stats.

---

## 🎙️ Debate Management (`/api/debate`)

### Get Topics
- **URL**: `/topics`
- **Method**: `GET`
- **Success Response**: `200 OK` with categorized list of predefined topics.

### Start Debate
- **URL**: `/start`
- **Method**: `POST`
- **Auth**: Required (JWT)
- **Body**:
  ```json
  {
    "topic": "AI will replace jobs",
    "category": "Technology",
    "difficulty": "Intermediate",
    "user_stance": "For"
  }
  ```
- **Success Response**: `201 Created` with initialized debate object and AI's opening statement.

### Send Message
- **URL**: `/message`
- **Method**: `POST`
- **Auth**: Required (JWT)
- **Body**:
  ```json
  {
    "debate_id": 123,
    "message": "I believe that AI will actually create more specialized jobs..."
  }
  ```
- **Success Response**: `200 OK` with AI response, turn score, fallacy report, and improvement tips.

### End Debate
- **URL**: `/end`
- **Method**: `POST`
- **Auth**: Required (JWT)
- **Body**: `{"debate_id": 123}`
- **Success Response**: `200 OK` with final summary, winner declaration, and updated streak information.

---

## 📊 Dashboard & Stats (`/api/dashboard`)

### Get Stats
- **URL**: `/stats`
- **Method**: `GET`
- **Auth**: Required (JWT)
- **Success Response**: `200 OK` with total debates, wins/losses, win rate, average score, and streak details.

### Get score history for charts
- **URL**: `/score-chart`
- **Method**: `GET`
- **Auth**: Required (JWT)
- **Success Response**: `200 OK` with score breakdown for the last 30 turns.

---

## 🏆 Leaderboard & Social (`/api/leaderboard`, `/api/share`)

### Get Leaderboard
- **URL**: `/api/leaderboard`
- **Method**: `GET`
- **Success Response**: `200 OK` with top-ranked users.

### Generate Share Link
- **URL**: `/api/share/<debate_id>`
- **Method**: `GET`
- **Success Response**: `200 OK` with a unique URL or UUID for sharing the debate summary.

---

## 🛠️ Admin (`/api/admin`)

- **URL**: `/stats`
- **Method**: `GET`
- **Auth**: Required (Admin Role)
- **Success Response**: `200 OK` with system-wide usage metrics (Total users, total debates, active sessions).
