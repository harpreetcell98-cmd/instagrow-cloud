import os
import sqlite3
from datetime import datetime, timezone
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DATABASE_PATH", "/data/instagrow.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)

app = FastAPI(title="InstaGrow Cloud", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                followers INTEGER NOT NULL,
                profile_visits INTEGER NOT NULL DEFAULT 0,
                reach INTEGER NOT NULL DEFAULT 0,
                note TEXT DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS ideas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                niche TEXT NOT NULL,
                audience TEXT NOT NULL,
                goal TEXT NOT NULL,
                hook TEXT NOT NULL,
                concept TEXT NOT NULL,
                caption TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

init_db()

class SnapshotIn(BaseModel):
    followers: int = Field(ge=0)
    profile_visits: int = Field(default=0, ge=0)
    reach: int = Field(default=0, ge=0)
    note: str = Field(default="", max_length=500)

class IdeaRequest(BaseModel):
    niche: str = Field(min_length=2, max_length=100)
    audience: str = Field(min_length=2, max_length=150)
    goal: str = Field(default="attract relevant followers", max_length=150)

@app.get("/")
def home():
    return FileResponse("static/index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "InstaGrow Cloud"}

@app.post("/api/snapshots")
def add_snapshot(item: SnapshotIn):
    now = datetime.now(timezone.utc).isoformat()
    with db() as conn:
        conn.execute(
            "INSERT INTO snapshots (followers, profile_visits, reach, note, created_at) VALUES (?, ?, ?, ?, ?)",
            (item.followers, item.profile_visits, item.reach, item.note, now)
        )
    return {"saved": True, "created_at": now}

@app.get("/api/overview")
def overview():
    with db() as conn:
        rows = conn.execute("SELECT * FROM snapshots ORDER BY id DESC LIMIT 30").fetchall()
    data = [dict(r) for r in rows]
    latest = data[0] if data else None
    previous = data[1] if len(data) > 1 else None
    growth = (latest["followers"] - previous["followers"]) if latest and previous else 0
    conversion = None
    if latest and latest["profile_visits"] > 0 and previous:
        conversion = round(max(growth, 0) / latest["profile_visits"] * 100, 2)
    return {
        "latest": latest,
        "previous": previous,
        "follower_change_since_previous": growth,
        "follow_conversion_estimate_pct": conversion,
        "history": list(reversed(data))
    }

@app.post("/api/ideas")
def create_ideas(req: IdeaRequest):
    # Rule-based starter generator. Replace with an LLM provider integration
    # after adding a server-side API key in the cloud environment.
    niche = req.niche.strip()
    audience = req.audience.strip()
    goal = req.goal.strip()
    templates = [
        ("Stop scrolling: 3 things {audience} should know about {niche}",
         "Create a 20–30 second Reel with three quick, useful tips. Open with a strong problem, show each tip with on-screen text, and finish with one clear reason to follow."),
        ("The biggest {niche} mistake I see beginners make",
         "Explain one common mistake, why it happens, and a simple correction. Use a before/after example and invite viewers to save the Reel."),
        ("A quick {niche} checklist for {audience}",
         "Present a practical five-point checklist. Keep each point short, use clear visuals, and make the final frame a saveable summary.")
    ]
    results = []
    now = datetime.now(timezone.utc).isoformat()
    with db() as conn:
        for hook_tpl, concept in templates:
            hook = hook_tpl.format(audience=audience, niche=niche)
            caption = (
                f"Useful {niche} advice for {audience}. Which point would you add? "
                f"Follow for more practical content. Goal: {goal}. "
                f"Use only relevant hashtags; avoid unrelated hashtag stuffing."
            )
            conn.execute(
                "INSERT INTO ideas (niche, audience, goal, hook, concept, caption, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (niche, audience, goal, hook, concept, caption, now)
            )
            results.append({"hook": hook, "concept": concept, "caption": caption})
    return {"ideas": results, "note": "Starter templates; connect an AI provider for customized generation."}

@app.get("/api/ideas")
def list_ideas():
    with db() as conn:
        rows = conn.execute("SELECT * FROM ideas ORDER BY id DESC LIMIT 30").fetchall()
    return {"ideas": [dict(r) for r in rows]}

@app.get("/api/instagram/status")
def instagram_status():
    # Official API integration is intentionally not enabled until the owner
    # configures a Meta app, permissions, and a professional Instagram account.
    configured = bool(os.getenv("META_ACCESS_TOKEN") and os.getenv("IG_USER_ID"))
    return {
        "connected": configured,
        "mode": "official_api_placeholder",
        "message": "Configure Meta app credentials and approved permissions to enable supported account insights and publishing."
    }
