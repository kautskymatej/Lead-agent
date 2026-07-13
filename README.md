# Lead Qualification Agent — Render Deploy Guide

## What You Need to Pick in Render

When you click **+ New** in Render, you'll see a menu. Here's what each option means in simple terms:

| Option | What It Is | Do You Need It? |
|--------|-----------|-----------------|
| **Static Site** | A painting. Just shows stuff. No brain. | ❌ NO — your agent needs to THINK |
| **Web Service** | A robot with a brain. Listens, thinks, responds. | ✅ YES — this is what you need |
| **Private Service** | A robot that hides from the internet | ❌ NO — your agent needs to be reachable |
| **Background Worker** | A robot that works without being asked | ❌ NO — your agent needs to RESPOND to requests |
| **Cron Job** | A robot with an alarm clock | ❌ NO — not for this |
| **Postgres** | A fancy filing cabinet for data | ❌ NO — we're using simple storage for now |

## Answer: Pick WEB SERVICE

Because your agent needs to:
1. **Listen** for leads coming from websites
2. **Think** (score them with AI)
3. **Respond** (send alerts, save data)

A Static Site is just a picture — it can't do any of that.

## Step-by-Step (15-Year-Old Edition)

### Step 1: Get These Files on GitHub
1. Go to github.com → Sign up (free)
2. Click the green **+** button → **New repository**
3. Name it `lead-agent`
4. Click **Create repository**
5. Click **uploading an existing file**
6. Drag ALL files from this folder into the box
7. Click **Commit changes**

### Step 2: Connect to Render
1. Go to dashboard.render.com → Sign up (free)
2. Click the purple **+ New** button
3. Click **Web Service**
4. Click **Build and deploy from a Git repository**
5. Find your `lead-agent` repo → Click **Connect**
6. Fill this in:
   - **Name**: `lead-agent`
   - **Region**: `Ohio (US East)` (or closest to you)
   - **Branch**: `main`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
7. Click **Create Web Service**

### Step 3: Wait for It to Build
- Render will show a progress bar
- It installs Python packages (from requirements.txt)
- It starts your agent
- This takes 2-3 minutes
- When it says "Your service is live", click the URL

### Step 4: Test It
Open your URL in browser. You should see:
```json
{"agent": "Lead Qualification Agent", "status": "running", "total_leads": 0}
```

Then test with this command (in Terminal or Command Prompt):
```bash
curl -X POST https://YOUR-URL.onrender.com/webhook   -H "Content-Type: application/json"   -d '{"name":"Test","email":"test@test.com","message":"Emergency pipe burst!","source":"website"}'
```

Then visit `https://YOUR-URL.onrender.com/panel` to see the dashboard!

## What Each URL Does
- `/` — Shows agent is alive
- `/webhook` — Where websites send leads (POST requests)
- `/dashboard` — JSON data about leads
- `/panel` — Pretty visual dashboard
- `/health` — For monitoring

## How to Connect a Real Website
Add this JavaScript to any contact form:
```javascript
fetch("https://YOUR-URL.onrender.com/webhook", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    phone: document.getElementById("phone").value,
    message: document.getElementById("message").value,
    source: "website"
  })
});
```

## Troubleshooting
- **Build failed?** Make sure `requirements.txt` is in the ROOT of your repo
- **Won't start?** Check Start Command has `--port $PORT` (not a number)
- **404 errors?** Make sure you're using the right URL path
- **CORS errors?** Already fixed in the code — shouldn't happen
