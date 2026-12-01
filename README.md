# NoticeLens

### Never miss an important college announcement again.

NoticeLens is a centralized college notice management platform designed to make academic announcements easier to access, organize, and track. It brings important information from notices and documents into one searchable dashboard, helping students stay informed about examinations, registrations, events, and deadlines.

<p align="center">
  **Live Demo:** [Visit NoticeLens](YOUR_RENDER_URL)
  &nbsp; | &nbsp;
  **Source Code:** [GitHub Repository](YOUR_GITHUB_URL)
</p>

---

## The Problem

College announcements are often scattered across notice boards, PDF documents, images, and different communication channels.

As a result:
- Students may overlook important announcements.
- Finding a particular notice can be time-consuming.
- Important dates and deadlines are easy to miss.
- Information contained in uploaded documents is not always easy to search or organize.

## Our Solution

NoticeLens provides a single interface to manage and explore college notices.

Instead of manually going through multiple documents, students can use one dashboard to add notices, extract document text, search announcements, filter by category, and identify upcoming deadlines.

## Key Features

| Feature | Description |
|---|---|
| Centralized Dashboard | Access college announcements from one interface. |
| Notice Management | Add and delete notice entries. |
| Smart Categorization | Automatically categorize notices using keyword-based rules. |
| Search & Filters | Find relevant notices through keyword search and category filters. |
| Deadline Detection | Identify dates mentioned in notice content and highlight upcoming deadlines. |
| PDF Text Extraction | Extract readable text from uploaded PDF documents. |
| Image OCR | Extract text from supported images using OCR. |
| Responsive Design | Access the platform across desktop and mobile devices. |

## How It Works

1. **Add a notice:** Enter notice information or upload a supported document.
2. **Extract information:** The application extracts text from PDFs and images.
3. **Organize:** Rule-based categorization assigns a relevant category, while date detection identifies potential deadlines.
4. **Discover:** Search and category filters help users locate relevant announcements.
5. **Manage:** Keep the dashboard organized by adding or deleting notices.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLite |
| PDF Processing | pypdf |
| Image Processing & OCR | Pillow, pytesseract, Tesseract OCR |
| Containerization | Docker |
| Deployment | Render |

## Architecture

```text
                 USER
                   |
                   v
          Responsive Web Interface
             HTML / CSS / JS
                   |
                   v
             FastAPI Backend
                   |
          +--------+--------+
          |        |        |
          v        v        v
        Notice   Document  Search &
       Management Extraction Filtering
          |        |
          |     +--+---+
          |     |      |
          |     v      v
          |    PDF    Image
          |  (pypdf)  (OCR)
          |     |      |
          +-----+------+
                |
                v
           SQLite Database
```

## Screenshots

Screenshots of the application can be added here to demonstrate the dashboard and its main workflows.

<!-- Add screenshots to a folder named screenshots and embed them below. -->

<!-- Example:
![NoticeLens Dashboard](screenshots/dashboard.png)
-->

## Deployment

NoticeLens is containerized using Docker and deployed on Render.

**Live application:** [Open NoticeLens](YOUR_RENDER_URL)

## Current Scope & Limitations

NoticeLens is currently an MVP. Its categorization and deadline detection use rule-based logic rather than an AI model. Search is keyword-based, and user authentication is not yet implemented.

The current database uses SQLite. Persistent storage needs to be configured for reliable retention of user-created notices across hosting restarts and redeployments.

Image OCR requires the Tesseract OCR application in the runtime environment.

## Future Roadmap

- AI-assisted notice understanding and categorization.
- More reliable deadline extraction and reminders.
- Student and administrator accounts.
- Persistent managed database.
- Improved OCR for scanned documents.
- Official notice publishing and verification workflows.

## Author

**Divyanshu Prajapati**

B.Tech Information Technology Student

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
