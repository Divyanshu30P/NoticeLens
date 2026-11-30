# NoticeLens

**Turn scattered college notices into searchable, actionable information.**

NoticeLens is a student-focused notice management web app. It provides one place to collect college announcements, organize them by category, search their contents, and keep track of deadlines.

## Features

- Clean, responsive student dashboard
- Add notices manually with title, content, category, source and deadline
- Search across notice title, body, category and source
- Filter by category and upcoming deadlines
- Automatic category suggestion and basic deadline extraction
- Upload PDF/image documents and extract text (OCR for images)
- Deadline overview and sample data on first launch
- SQLite database; no external database account required
- Delete notices from the dashboard

## Tech stack

- **Frontend:** HTML, CSS, vanilla JavaScript
- **Backend:** Python, FastAPI
- **Database:** SQLite
- **Document processing:** pypdf, Tesseract OCR (optional at runtime)

## Run locally

Requires Python 3.10 or newer.

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/NoticeLens.git
cd NoticeLens

# 2. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000**.

The app creates its SQLite database and inserts sample notices automatically on first launch.

## Document extraction notes

- **Text-based PDFs:** extracted using `pypdf`.
- **Scanned PDFs:** OCR is not included in this MVP. They need a separate OCR pipeline.
- **Images:** install the Tesseract OCR application on your operating system. Then install the Python dependencies from `requirements.txt`. If Tesseract is not on PATH, configure `pytesseract.pytesseract.tesseract_cmd` in `app/main.py`.
- You can always paste notice text manually if extraction is unavailable.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/notices` | List/search/filter notices |
| GET | `/api/stats` | Dashboard counts |
| POST | `/api/notices` | Create a notice |
| POST | `/api/extract` | Extract text from an uploaded document |
| DELETE | `/api/notices/{id}` | Delete a notice |
| GET | `/health` | Health check |

Interactive API documentation is available at **/docs** while the server is running.

## Deploy

### Render (Docker)

1. Push this repository to GitHub.
2. Create a new **Web Service** on Render and connect the repository.
3. Select **Docker** as the runtime.
4. Deploy. The Dockerfile starts the FastAPI app on Render's assigned port.

For persistent notices and uploads on a hosted instance, attach a persistent disk and mount it at `/app/data`. Without persistent storage, local SQLite data may be lost when the host replaces the container.

## Current MVP limitations

- This version uses rule-based categorization and deadline detection, not a generative AI model.
- No user accounts or private per-student workspaces yet. Do not upload confidential student records.
- Search is keyword-based; natural-language semantic search is a planned enhancement.
- The app is a working prototype, not an official university notice system. Verify important dates and eligibility against the original notice.

## Suggested next improvements

1. Add college-specific workspaces and student/admin roles.
2. Add verified notice sources and duplicate detection.
3. Add semantic search and multilingual summaries.
4. Add opt-in email/calendar reminders.
5. Add OCR for scanned PDFs and better date parsing.

## License

MIT — see [LICENSE](LICENSE).
