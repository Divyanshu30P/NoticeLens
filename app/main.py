from __future__ import annotations
from datetime import datetime, date
from pathlib import Path
import re
import shutil
import sqlite3
import uuid

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data"
UPLOADS = DATA / "uploads"
DB = DATA / "noticelens.db"
STATIC = BASE / "static"
UPLOADS.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="NoticeLens", description="A student-focused college notice intelligence platform")
app.mount("/static", StaticFiles(directory=STATIC), name="static")

CATEGORIES = ["Exams", "Internships", "Scholarships", "Events", "Academics", "Placements", "Other"]

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            category TEXT NOT NULL,
            source TEXT DEFAULT '',
            deadline TEXT DEFAULT '',
            notice_date TEXT DEFAULT '',
            filename TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )""")
        count = con.execute("SELECT COUNT(*) FROM notices").fetchone()[0]
        if count == 0:
            samples = [
                ("Summer Research Internship Applications", "Applications are invited from first and second year students for the Summer Research Internship. Submit your CV and statement of purpose by 15 December 2026. Shortlisted candidates will be contacted by email.", "Internships", "Training & Placement Cell", "2026-12-15"),
                ("End Semester Examination Form", "All students must complete the online examination form and verify their subjects before 8 December 2026. Late submissions may not be accepted.", "Exams", "Academic Section", "2026-12-08"),
                ("Merit Scholarship Renewal", "Eligible students are requested to submit their scholarship renewal documents. Required documents include marksheet, income certificate and bank details. Last date: 20 December 2026.", "Scholarships", "Student Welfare Office", "2026-12-20"),
                ("Annual Technical Festival Registration", "Registrations are open for the annual technical festival. Students can participate in coding, robotics and design events. Register by 10 January 2027.", "Events", "Technical Society", "2027-01-10"),
            ]
            con.executemany("INSERT INTO notices(title,body,category,source,deadline,created_at) VALUES(?,?,?,?,?,?)",
                [(t,b,c,s,d,datetime.now().isoformat(timespec="seconds")) for t,b,c,s,d in samples])

init_db()

def extract_text(path: Path, suffix: str) -> str:
    """Extract text from PDF or image. OCR requires Tesseract installed on the host."""
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except Exception as exc:
            raise ValueError(f"Could not read PDF: {exc}")
    if suffix in {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}:
        try:
            from PIL import Image
            import pytesseract
            return pytesseract.image_to_string(Image.open(path)).strip()
        except ImportError:
            raise ValueError("Image OCR dependencies are missing. Install Pillow and pytesseract, plus the Tesseract OCR application.")
        except Exception as exc:
            raise ValueError(f"Image OCR failed: {exc}")
    raise ValueError("Only PDF and image files are supported.")

def classify(text: str) -> str:
    s = text.lower()
    rules = {
        "Internships": ["internship", "intern", "research assistant", "summer training"],
        "Scholarships": ["scholarship", "fellowship", "financial aid", "stipend"],
        "Exams": ["examination", "exam form", "mid semester", "end semester", "date sheet", "admit card"],
        "Placements": ["placement", "campus recruitment", "job opening", "company drive"],
        "Events": ["festival", "workshop", "hackathon", "seminar", "competition", "event"],
        "Academics": ["assignment", "attendance", "class", "timetable", "academic", "registration"]
    }
    for category, words in rules.items():
        if any(word in s for word in words):
            return category
    return "Other"

def find_deadline(text: str) -> str:
    patterns = [
        r"(?:last date|deadline|submit(?:ted)? by|register by|apply by|before)\s*[:\-]?\s*(\d{1,2}[\s/-][A-Za-z]{3,9}[\s/-]\d{2,4}|\d{1,2}[\s/-]\d{1,2}[\s/-]\d{2,4})",
        r"(\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4})"
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.I)
        if match:
            raw = match.group(1)
            for fmt in ("%d %B %Y", "%d %b %Y", "%d/%m/%Y", "%d-%m-%Y", "%d/%m/%y", "%d-%m-%y"):
                try:
                    return datetime.strptime(re.sub(r"\s+", " ", raw), fmt).date().isoformat()
                except ValueError:
                    pass
    return ""

def summarize(text: str, max_chars: int = 260) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_chars:
        return clean
    stop = clean.rfind(" ", 0, max_chars)
    return clean[:stop if stop > 0 else max_chars] + "…"

@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")

@app.get("/api/notices")
def list_notices(q: str = "", category: str = "All", upcoming: bool = False):
    with connect() as con:
        rows = con.execute("SELECT * FROM notices ORDER BY CASE WHEN deadline='' THEN 1 ELSE 0 END, deadline ASC, id DESC").fetchall()
    today = date.today().isoformat()
    result = []
    for row in rows:
        item = dict(row)
        haystack = (item["title"] + " " + item["body"] + " " + item["category"] + " " + item["source"]).lower()
        if q and not all(term in haystack for term in q.lower().split()):
            continue
        if category != "All" and item["category"] != category:
            continue
        if upcoming and (not item["deadline"] or item["deadline"] < today):
            continue
        item["summary"] = summarize(item["body"])
        item["days_left"] = (date.fromisoformat(item["deadline"]) - date.today()).days if item["deadline"] else None
        result.append(item)
    return {"notices": result, "total": len(result), "categories": CATEGORIES}

@app.get("/api/stats")
def stats():
    with connect() as con:
        total = con.execute("SELECT COUNT(*) FROM notices").fetchone()[0]
        upcoming = con.execute("SELECT COUNT(*) FROM notices WHERE deadline >= ?", (date.today().isoformat(),)).fetchone()[0]
        categories = con.execute("SELECT category, COUNT(*) AS count FROM notices GROUP BY category").fetchall()
    return {"total": total, "upcoming": upcoming, "categories": {r["category"]: r["count"] for r in categories}}

@app.post("/api/notices")
async def create_notice(title: str = Form(...), body: str = Form(...), category: str = Form("Other"),
                        source: str = Form(""), deadline: str = Form(""), notice_date: str = Form(""),
                        file: UploadFile | None = File(None)):
    if not title.strip() or not body.strip():
        raise HTTPException(400, "Title and notice text are required.")
    if category not in CATEGORIES:
        category = "Other"
    filename = ""
    if file and file.filename:
        suffix = Path(file.filename).suffix.lower()
        if suffix not in {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}:
            raise HTTPException(400, "Upload a PDF or image.")
        safe_name = f"{uuid.uuid4().hex}{suffix}"
        destination = UPLOADS / safe_name
        with destination.open("wb") as out:
            shutil.copyfileobj(file.file, out)
        filename = safe_name
        if not body.strip():
            try:
                body = extract_text(destination, suffix)
            except ValueError as exc:
                destination.unlink(missing_ok=True)
                raise HTTPException(400, str(exc))
    if not deadline:
        deadline = find_deadline(body)
    with connect() as con:
        cur = con.execute("""INSERT INTO notices(title,body,category,source,deadline,notice_date,filename,created_at)
            VALUES(?,?,?,?,?,?,?,?)""",
            (title.strip(), body.strip(), category, source.strip(), deadline, notice_date,
             filename, datetime.now().isoformat(timespec="seconds")))
        notice_id = cur.lastrowid
    return {"ok": True, "id": notice_id, "detected_category": classify(title + " " + body),
            "detected_deadline": find_deadline(body)}

@app.post("/api/extract")
async def extract_notice(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff"}:
        raise HTTPException(400, "Upload a PDF or image.")
    temp = UPLOADS / f"temp-{uuid.uuid4().hex}{suffix}"
    try:
        with temp.open("wb") as out:
            shutil.copyfileobj(file.file, out)
        text = extract_text(temp, suffix)
        return {"text": text, "suggested_category": classify(text), "suggested_deadline": find_deadline(text)}
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    finally:
        temp.unlink(missing_ok=True)

@app.delete("/api/notices/{notice_id}")
def delete_notice(notice_id: int):
    with connect() as con:
        row = con.execute("SELECT filename FROM notices WHERE id=?", (notice_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Notice not found.")
        con.execute("DELETE FROM notices WHERE id=?", (notice_id,))
    if row["filename"]:
        (UPLOADS / row["filename"]).unlink(missing_ok=True)
    return {"ok": True}

@app.get("/health")
def health():
    return {"status": "ok", "app": "NoticeLens"}
