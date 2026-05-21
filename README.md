# 🛡️ AI-Powered Multi-Modal Content Moderation Platform

A production-grade, full-stack AI safety system combining **image moderation**, **video analysis**, and **audio transcription** into one unified platform.

Built as a resume-worthy ML engineering project covering the full stack: React frontend → FastAPI backend → TensorFlow/Keras + OpenCV + Whisper AI engine.

---

## ✨ Features

| Feature | Details |
|---|---|
| 🖼️ **Image Moderation** | NSFW / Adult, Violence, Minor-sensitive detection via EfficientNetB0 |
| 🎬 **Video Moderation** | Frame extraction (OpenCV) + per-frame classification with flagged timestamps |
| 🎙️ **Audio Analysis** | Whisper transcription + harmful keyword detection |
| 📊 **Dashboard** | Charts, risk breakdown, recent reports |
| 🔐 **JWT Auth** | Register / Login with bcrypt-hashed passwords |
| 📁 **Report System** | Auto-saved JSON reports per moderation job |
| 🐳 **Docker** | Full docker-compose setup (backend + frontend + MongoDB) |
| 🎨 **Dark UI** | React + Tailwind, drag-and-drop upload, confidence score bars |

---

## 🏗️ Architecture

```
AI-Content-Safety-Platform/
├── frontend/                  # React + Tailwind (Vite)
│   ├── src/
│   │   ├── components/        # Layout, DropZone, ModerationResult
│   │   ├── pages/             # Dashboard, Image, Video, Reports, Login
│   │   └── context/           # AuthContext (JWT)
│   └── ...
│
├── backend/                   # FastAPI
│   ├── main.py
│   ├── routes/                # image_routes, video_routes, report_routes, auth_routes
│   ├── middleware/            # JWT auth
│   └── config/                # Settings (pydantic-settings)
│
├── ai_engine/
│   ├── image_moderation/      # EfficientNetB0 classifier
│   ├── video_moderation/      # OpenCV frame extractor + classifier
│   ├── audio_analysis/        # Whisper transcription + keyword detection
│   ├── models/                # Pre-trained weights (place .h5 here)
│   └── shared/                # Report generator
│
├── uploads/                   # Saved user uploads
├── reports/                   # JSON moderation reports
├── requirements.txt
├── docker-compose.yml
└── README.md
```

---

## 🚀 Quick Start (Local)

### 1. Clone & install backend

```bash
git clone https://github.com/YOUR_USERNAME/AI-Content-Safety-Platform.git
cd AI-Content-Safety-Platform

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — set SECRET_KEY at minimum
```

### 3. Run backend

```bash
uvicorn backend.main:app --reload --port 8000
# API docs → http://localhost:8000/api/docs
```

### 4. Run frontend

```bash
cd frontend
npm install
npm run dev
# App → http://localhost:3000
```

---

## 🐳 Docker (one command)

```bash
cp .env.example .env
docker-compose up --build
```

- Frontend: http://localhost:3000  
- API docs: http://localhost:8000/api/docs  
- MongoDB: localhost:27017

---

## 🤖 AI Models

### Image Classifier (EfficientNetB0)
- **Classes**: `adult`, `normal`, `violent`
- **Original project accuracy**: 97.04% (EfficientNet), 95.9% (YOLOv8)
- **Place your `.h5` weights** at: `ai_engine/models/image_model.h5`
- Without weights, the system runs in **mock/dev mode** (random plausible outputs)

### Video Moderation
- Extracts 1 frame every 2 seconds (configurable)
- Runs image classifier on each frame
- Returns flagged timestamps with labels + confidence

### Audio Analysis (Whisper)
- Default model: `base` (fast, ~74MB)
- Upgrade to `small` / `medium` for better accuracy
- Harmful keyword list in `ai_engine/audio_analysis/audio_analyzer.py`

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/auth/register` | Register new user |
| `POST` | `/api/auth/login` | Login → JWT token |
| `GET`  | `/api/auth/me` | Current user info |
| `POST` | `/api/moderate/image` | Analyze an image |
| `POST` | `/api/moderate/video` | Analyze a video |
| `GET`  | `/api/reports/` | List all reports |
| `GET`  | `/api/reports/{id}` | Get specific report |
| `GET`  | `/api/health` | Health check |

Full interactive docs: **http://localhost:8000/api/docs**

---

## 🔧 Configuration

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | `change-me` | JWT signing secret |
| `MAX_IMAGE_SIZE_MB` | `10` | Max image upload size |
| `MAX_VIDEO_SIZE_MB` | `200` | Max video upload size |
| `MONGO_URI` | `mongodb://localhost:27017` | MongoDB connection |

---

## 📦 Tech Stack

**Frontend**: React 18, Vite, Tailwind CSS, Recharts, React Dropzone, React Router  
**Backend**: FastAPI, Uvicorn, Pydantic v2, python-jose (JWT), Passlib (bcrypt)  
**AI Engine**: TensorFlow/Keras (EfficientNetB0), OpenCV, OpenAI Whisper  
**Infrastructure**: Docker, Nginx, MongoDB (optional)

---

## 📝 Project Origin

This platform merges:
1. **NSFW Content Classifier** — multi-backbone image classification (EfficientNet, ResNet34, ViT, YOLOv8) with 97% accuracy
2. **Video Moderation Pipeline** — OpenCV frame extraction + Whisper audio transcription

Into one unified production-grade platform.

---

## 🎓 Resume Highlights

- **Full-stack ML deployment**: PyTorch/TF model → FastAPI → React
- **Multi-modal AI**: vision + audio analysis in one pipeline
- **Production patterns**: JWT auth, modular architecture, Docker, report system
- **Real-world dataset**: trained on adult/normal/violent image categories

---

## 📄 License

MIT — free for personal and commercial use.
