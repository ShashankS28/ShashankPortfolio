from contextlib import asynccontextmanager
from email.message import EmailMessage
import os
from pathlib import Path
import smtplib
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = Path(os.getenv("PORTFOLIO_DB_PATH", str(Path(__file__).with_name("portfolio.db"))))
CORS_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "PORTFOLIO_CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

PROJECTS = [
    {"id":"railway","number":"01","name":"Railway Management System","category":"FULL STACK · PYTHON","description":"A booking and availability system for train journeys, built around clear status updates and reliable records.","details":["Live seat availability","Booking and cancellation flow","Fare calculation","SQL backed transaction records"],"stack":["Python","SQL","HTML","CSS","JavaScript"],"href":"https://github.com/ShashankS28/RailwayMangementSystem","accent":"blue"},
    {"id":"mri","number":"02","name":"Brain MRI Image Synthesis","category":"MACHINE LEARNING · GANs","description":"A research project exploring GAN generated MRI images for data augmentation alongside tumor classification with deep learning.","details":["GAN based image synthesis","CNN tumor classification","Structured preprocessing pipeline","Reported validation improvement from 92.5% to 97.8%"],"stack":["Python","TensorFlow","Keras","CNN","GANs"],"href":"https://github.com/ShashankS28/Brain-MRI-Image-Synthesis-Using-GAN","accent":"lime"},
    {"id":"tictactoe","number":"03","name":"Tic Tac Toe","category":"PYTHON · GAME","description":"A compact Python project demonstrating game logic and a clean approach to an approachable classic.","details":["Python project","Game state and turn logic"],"stack":["Python"],"href":"https://github.com/ShashankS28/tictactoe","accent":"coral"},
    {"id":"rock","number":"04","name":"Rock Paper Scissors","category":"PYTHON · GAME","description":"A small Python game project from the public GitHub portfolio.","details":["Python project","Interactive game flow"],"stack":["Python"],"href":"https://github.com/ShashankS28/rock","accent":"lavender"}
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
    yield

app = FastAPI(title="Shashank S Portfolio API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["GET", "POST"], allow_headers=["*"])

class Message(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    message: str = Field(min_length=10, max_length=3000)

def send_contact_email(message: Message) -> bool:
    """Send a notification when SMTP settings are present; otherwise leave the message stored."""
    host = os.getenv("PORTFOLIO_SMTP_HOST")
    username = os.getenv("PORTFOLIO_SMTP_USERNAME")
    password = os.getenv("PORTFOLIO_SMTP_PASSWORD")
    sender = os.getenv("PORTFOLIO_FROM_EMAIL", username or "")
    recipient = os.getenv("PORTFOLIO_TO_EMAIL", "sshashank2028@gmail.com")
    if not all((host, username, password, sender, recipient)):
        return False

    safe_name = " ".join(message.name.split())
    email = EmailMessage()
    email["Subject"] = f"Portfolio contact from {safe_name}"
    email["From"] = sender
    email["To"] = recipient
    email["Reply-To"] = str(message.email)
    email.set_content(
        f"Name: {safe_name}\n"
        f"Email: {message.email}\n\n"
        f"{message.message.strip()}"
    )

    port = int(os.getenv("PORTFOLIO_SMTP_PORT", "587"))
    use_ssl = os.getenv("PORTFOLIO_SMTP_SSL", "false").lower() == "true"
    client_type = smtplib.SMTP_SSL if use_ssl else smtplib.SMTP
    with client_type(host, port, timeout=15) as smtp:
        if not use_ssl:
            smtp.starttls()
        smtp.login(username, password)
        smtp.send_message(email)
    return True

@app.get("/api/health")
def health():
    return {"status":"ok"}

@app.get("/api/profile")
def profile():
    return {
        "name":"Shashank S", "role":"Full Stack Developer", "location":"Mysuru, Karnataka, India",
        "summary":"MCA graduate and aspiring software developer working across Python, web development, APIs, and applied machine learning. I enjoy turning practical problems into clear, dependable software.",
        "links":{"github":"https://github.com/ShashankS28","linkedin":"https://www.linkedin.com/in/shashank-s2728"},
        "experience":[{"role":"Data Science Intern","company":"EdiGlobe","period":"Aug 2024 – Sep 2024","description":"Contributed to data analysis and modeling work, collaborating on team projects while building practical data science experience."}],
        "education":[{"degree":"Master of Computer Applications","school":"SBRR Mahajana First Grade College, Mysuru","period":"2023 – 2025","score":"CGPA 7.6/10"},{"degree":"B.Sc. Computer Science","school":"Sarada Vilas College, Mysuru","period":"2020 – 2023","score":"CGPA 7.1/10"}],
        "skills":["Python","React","JavaScript","FastAPI","Django","Flask","REST APIs","SQL","MongoDB","TensorFlow","Keras","Git","Docker","Kafka"]
    }

@app.get("/api/projects")
def projects():
    return PROJECTS

@app.post("/api/contact", status_code=201)
def contact(message: Message):
    try:
        with sqlite3.connect(DB_PATH) as db:
            cursor = db.execute("INSERT INTO messages (name, email, message) VALUES (?, ?, ?)", (message.name.strip(), str(message.email), message.message.strip()))
            message_id = cursor.lastrowid
    except sqlite3.Error as exc:
        raise HTTPException(status_code=500, detail="The message could not be saved. Please email instead.") from exc

    try:
        email_sent = send_contact_email(message)
    except (OSError, smtplib.SMTPException, ValueError):
        email_sent = False
        delivery = "failed"
    else:
        delivery = "sent" if email_sent else "not_configured"
    return {"ok":True, "id":message_id, "delivery":delivery}

