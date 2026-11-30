# jana-seva-connect
A multilingual civic complaint management platform that helps citizens report local issues, track complaint status, and connect with municipal authorities through Tamil and English voice assistance.
# Jana Seva Connect 🏙️

### A Better City Starts With Your Voice.

**Jana Seva Connect** is a multilingual civic complaint management platform designed to make reporting local issues easier and improve communication between citizens and municipal authorities.

The platform allows citizens to report everyday civic problems, track complaint progress, and access services through a simple interface with Tamil and English language support.

## 1. The Problem

Citizens often face difficulties reporting common civic issues such as:

- Garbage accumulation
- Road damage and potholes
- Water supply problems
- Drainage issues
- Streetlight failures

Traditional complaint processes can be time-consuming and may not provide an easy way to track complaint progress. Language barriers can also make digital services difficult for some citizens to use.

## 2. Our Solution

Jana Seva Connect provides a digital platform where citizens can submit complaints, receive complaint details and track their progress.

It also provides an officer-facing dashboard to help municipal authorities view and manage complaints.

The platform supports Tamil and English to improve accessibility for citizens.

## 3. Key Features

- **Citizen Portal:** Allows citizens to submit civic complaints easily.
- **Voice Assistance:** Supports voice-based interaction using browser speech features.
- **Multilingual Support:** Provides Tamil and English language options.
- **Complaint Tracking:** Enables citizens to check complaint details and progress.
- **Complaint Classification:** Categorises complaints based on reported issue types.
- **Officer Dashboard:** Helps officers view and manage submitted complaints.
- **Status Management:** Allows complaint progress to be updated.

## 4. Technology Stack

| *Component* | *Technology* |
|---|---|
| Frontend | Vue.js 3, HTML, CSS, JavaScript |
| Frontend Build Tool | Vite |
| Backend | Python, Flask |
| Database | SQLite |
| ORM | Flask-SQLAlchemy |
| Voice Transcription | Groq Whisper |
| AI Processing | Groq GPT-OSS |
| Background Tasks | Celery |
| Message Broker | Redis |
| Containerisation | Docker, Docker Compose |
| Production Server | Gunicorn |

# 🔄 How It Works

1. A citizen opens the Jana Seva Connect portal.
2. The citizen enters a civic complaint using voice or text.
3. The system assists with complaint classification.
4. The citizen reviews and submits the complaint.
5. The complaint is stored in the application database.
6. Municipal officers can access complaints through the officer dashboard.
7. Citizens can track their complaint status.
## 🚀 Getting Started

### Prerequisites

Make sure you have installed:

- Git
- Docker Desktop
- Docker Compose

### Installation
How GitHub → Docker → Application works
1. GitHub – Get the project
   
   Your friend clones the repository onto their computer.
   git clone https://github.com/Priyadharshinibai0206/jana-seva-connect.git
2. Open the project
   cd jana-seva-connect
   
   
   Open this folder in VS Code.
3. Configure environment variables
   
   Create a local .env file using .env.example as a reference. Add the required API key and other secrets.
4. Start Docker Desktop
   
   Make sure Docker Desktop is running.
5. Build and run Docker
   docker compose up --build
   
   
   Docker reads the Dockerfile and Docker Compose configuration.
6. Docker builds the application
   - Installs frontend dependencies using npm.
   - Builds the Vue frontend.
   - Installs Python backend dependencies.
   - Copies the frontend build into the backend image.
   - Prepares the database and sample data.
   - Starts the Flask application using Gunicorn.
7. Open the application
   
   Visit:
   
   http://localhost:5000
   
   Your Jana Seva Connect application should open!

## 5. Future Scope

Jana Seva Connect can be further developed with the following improvements:

- **Improved AI-powered complaint classification.**

- **Better support for regional languages.**

- **Advanced voice assistance.**

- **Real-time notifications.**

- **Improved location-based complaint reporting.**

- **Integration with municipal service systems.**

## 6. Project Vision

Our vision is to make civic services more accessible, transparent, and citizen-friendly.

By providing a common platform for citizens and municipal officers, Jana Seva Connect aims to encourage public participation, improve complaint management, and contribute to cleaner and better-managed communities.

---

**Jana Seva Connect – Every Voice Matters. Every Issue Deserves Attention.**
