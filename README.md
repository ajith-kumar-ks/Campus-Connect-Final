# CampusConnect 🎓

**CampusConnect** is a college event and club management platform designed to simplify how students discover events, join clubs, register for activities, and manage their campus participation.

The platform provides a centralized place for students and club organizers to manage college events efficiently.

## ✨ Features

### 👤 User Management
- User registration and login.
- Secure password hashing.
- JWT-based authentication.
- Role-based access control.

### 🏛️ Club Management
- Create and manage college clubs.
- View available clubs.
- Join clubs as a student.
- Manage club memberships.
- Promote or demote club members.

### 📅 Event Management
- Create events for clubs.
- Publish and manage events.
- View published events.
- Set registration deadlines.
- View event participants.

### 📝 Event Registration
- Register for events.
- View registered events.
- Prevent registrations after deadlines.

### 📊 Additional Features
- Role-based dashboards.
- Export participant data as CSV.
- Interactive API documentation using Swagger UI.

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT |
| API Testing | Postman |
| Containerization | Docker |
| Container Orchestration | Docker Compose |
| Web Server / Reverse Proxy | Nginx |

## 📁 Project Structure

```text
Campus-Connect/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── routers/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── Dockerfile
│   └── nginx.conf
│
├── data/                  # created automatically; holds campusconnect.db (local runs)
│
├── compose.yaml
├── .dockerignore
├── .gitignore
└── README.md
```

## 🚀 Running Locally

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Campus-Connect
```

### 2. Backend Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r backend/requirements.txt
```

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
```

`DATABASE_URL` is optional locally; it defaults to `./data/campusconnect.db` (the `data/` folder is created automatically).

Run the backend:

```bash
uvicorn backend.app.main:app --reload
```

Backend:

`http://localhost:8000`

API documentation:

`http://localhost:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

`http://localhost:5173`

## 🐳 Running with Docker Compose

CampusConnect supports containerized deployment using Docker Compose.

### Prerequisites

- Docker Desktop
- Docker Compose

### 1. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=sqlite:////app/data/campusconnect.db
SECRET_KEY=your-secret-key
```

Use a strong, unique secret key. Never commit your `.env` file to GitHub.

### 2. Build and start the application

From the project root, run:

```bash
docker compose up --build -d
```

This starts:

- **Backend container:** Runs the FastAPI application.
- **Frontend container:** Serves the React production build through Nginx.
- **Docker network:** Allows the frontend's Nginx server to communicate with the backend.
- **Named volume:** Persists the SQLite database independently of the backend container.

### 3. Access the application

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend health check | http://localhost:3000/api/v1/health |
| Swagger API documentation | http://localhost:3000/docs |

### 4. Useful Docker Compose Commands

| Command | Description |
|---|---|
| `docker compose up -d` | Start containers |
| `docker compose up --build -d` | Rebuild and start |
| `docker compose ps` | View running services |
| `docker compose logs -f` | View live logs |
| `docker compose restart` | Restart services |
| `docker compose down` | Stop and remove containers and network |

**Note:** The SQLite database is stored in a named Docker volume, so it persists when containers are recreated. Avoid `docker compose down -v` unless you intentionally want to delete the volume.

## 🏗️ Docker Architecture

```text
                 Browser
                    |
             localhost:3000
                    |
                    v
          Frontend Container
             React + Nginx
                    |
             /api/ requests
                    |
             Docker Network
                    |
                    v
           Backend Container
                 FastAPI
                    |
                    v
             Docker Volume
                SQLite
```

Nginx serves the React frontend and forwards API requests to the backend using the Docker Compose service name.

## 🔮 Future Improvements

- QR-code-based event attendance.
- Automated certificate generation.
- Team formation for events.
- Advanced event analytics.
- Email notifications and reminders.

## 👨‍💻 About

CampusConnect is a learning project focused on exploring full-stack development, REST APIs, authentication, database management, containerization, and application deployment.

---

**CampusConnect — Bringing Campus Communities Together!**