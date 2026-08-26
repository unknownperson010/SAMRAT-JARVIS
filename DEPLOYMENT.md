# 🚀 SAMRAT JARVIS - Deployment & Publishing Guide

This guide explains how to publish **SAMRAT JARVIS** to GitHub and deploy both the Frontend HUD and Backend Neural Server to the cloud or self-hosted servers.

---

## 📦 Part 1: Publishing to GitHub

### 1. Initialize Git & Connect Remote
Open your terminal in the exported project directory:
```bash
git init
git add .
git commit -m "Initial release: SAMRAT JARVIS v2.0 with 30 capabilities and zero-lag architecture"
```

### 2. Create a GitHub Repository & Push
1. Go to [GitHub New Repository](https://github.com/new).
2. Name your repository (e.g. `SAMRAT-JARVIS`).
3. Set visibility to **Public** or **Private**.
4. Push your code:
```bash
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/SAMRAT-JARVIS.git
git push -u origin main
```

---

## 🌐 Part 2: Web Deployment Options

### Option A: Vercel (Frontend HUD) + Render / Railway (Backend)

#### 1. Deploy Frontend on Vercel
1. Import your GitHub repository to [Vercel](https://vercel.com).
2. Framework Preset: **Vite**.
3. Set Environment Variable:
   - `VITE_BACKEND_URL`: `https://your-backend-service.onrender.com`
4. Click **Deploy**.

#### 2. Deploy Backend on Render
1. Create a **Web Service** on [Render](https://render.com).
2. Connect your GitHub repository.
3. Settings:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python backend/server.py`
4. Add Environment Variables:
   - `GEMINI_API_KEY`: Your Gemini API key from Google AI Studio.
   - `HOST`: `0.0.0.0`
   - `PORT`: `8000`
5. Click **Create Web Service**.

---

### Option B: Docker / Docker Compose (Full-Stack)

You can run the complete stack on any Linux VPS (Ubuntu, Debian, AWS EC2, DigitalOcean):

```bash
# 1. Clone repository
git clone https://github.com/YOUR_USERNAME/SAMRAT-JARVIS.git
cd SAMRAT-JARVIS

# 2. Configure environment
cp .env.example .env
# Edit .env with your GEMINI_API_KEY

# 3. Build and launch containers
docker-compose up -d --build

# 4. View logs
docker-compose logs -f
```

---

## 💻 Part 3: Running Locally (Windows Desktop)

```powershell
# 1. Install Python dependencies
py -3.10 -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# 2. Install Node dependencies
npm install

# 3. Launch the unified Desktop app
npm run dev
```
