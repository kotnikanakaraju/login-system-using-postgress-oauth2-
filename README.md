# 🔐 FastAPI Authentication System (OAuth2 Without Secret Key)

## 📌 Project Overview

This project implements a **production-style authentication system** using **FastAPI**, **PostgreSQL**, and **OAuth2 Password Flow**.

Unlike typical implementations, this system:

* ❌ Does NOT use JWT or secret keys
* ✅ Uses **stateful authentication (DB-based tokens)**
* ✅ Supports **Access Token + Refresh Token** mechanism

---

## 🚀 Features

* 👤 User Registration (with password hashing using bcrypt)
* 🔑 Login with OAuth2 Password Flow
* 🎫 Access Token (short-lived)
* 🔄 Refresh Token (long-lived)
* 🔐 Protected APIs (Authorization required)
* 🗄️ PostgreSQL database integration
* ♻️ Token expiry & refresh mechanism

---

## 🏗️ Tech Stack

* **Backend**: FastAPI
* **Database**: PostgreSQL
* **ORM**: SQLAlchemy
* **Authentication**: OAuth2 (Password Flow)
* **Hashing**: Passlib (bcrypt)
* **Server**: Uvicorn

---

## ⚙️ Installation

### 1️⃣ Clone Repository

```bash
git clone <your-repo-url>
cd fastapi-auth-system
```

### 2️⃣ Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary passlib[bcrypt] python-multipart
```

### 3️⃣ Configure Database

Update database URL in code:

```python
DATABASE_URL = "postgresql://username:password@localhost:5432/fastapi_db"
```

---

## ▶️ Run Application

```bash
uvicorn main:app --reload
```

Open:

* 🌐 API: http://127.0.0.1:8000
* 📄 Docs: http://127.0.0.1:8000/docs

---

## 🔄 API Flow

### 1️⃣ Register User

```http
POST /register
```

**Form Data:**

```
username=raju
password=1234
```

---

### 2️⃣ Login

```http
POST /login
```

**Response:**

```json
{
  "access_token": "uuid-token",
  "refresh_token": "uuid-token",
  "token_type": "bearer"
}
```

---

### 3️⃣ Access Protected API

```http
GET /profile
Authorization: Bearer <access_token>
```

---

### 4️⃣ Refresh Token

```http
POST /refresh
```

**Form Data:**

```
refresh_token=<your_refresh_token>
```

---

## 🔐 Authentication Design

This project uses **opaque tokens (UUID)** instead of JWT.

### 🔹 How it works:

* Tokens are stored in the database
* Every request validates token via DB lookup
* Access tokens expire quickly (15 mins)
* Refresh tokens generate new access tokens

---

## ⚖️ Pros & Cons

### ✅ Advantages

* Easy token revocation
* No secret key management
* More control over sessions

### ❌ Limitations

* Requires DB lookup on every request
* Less scalable than JWT
* Not stateless

---

## 🧠 Interview Explanation

> This system uses **stateful OAuth2 authentication** where tokens are stored in a database instead of being self-contained like JWT.

* No secret key required
* Token validation happens via DB lookup
* Suitable for systems requiring strict session control

---

## 🔮 Future Enhancements

* 🔥 JWT-based authentication (stateless)
* 🔥 Role-Based Access Control (RBAC)
* 🔥 Redis caching for tokens
* 🔥 Docker deployment
* 🔥 OAuth with Google / GitHub (SSO)

---

## 📂 Project Structure

```
fastapi-auth-system/
│
├── main.py
├── models.py
├── database.py
├── requirements.txt
└── README.md
```

---

## 👨‍💻 Author

**Your Name**

---

## ⭐ If you like this project

Give it a ⭐ on GitHub!
