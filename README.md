# kb-sync-bot

Automated knowledge base sync pipeline that scrapes support articles from the Zendesk Help Center API into clean Markdown, detects deltas via SHA-256 hashing, and uploads only new or updated files to the **Google Gemini File API** on a daily schedule.

## 1. Setup

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file from the sample template and add your API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

## 2. How to Run Locally

**With Python:**
```bash
python main.py
```

**With Docker:**
```bash
docker build -t kb-sync-bot .
docker run --rm -e GEMINI_API_KEY="your_gemini_api_key_here" kb-sync-bot
```

## 3. Chunking & Delta Strategy

* **Scraping & Cleaning:** Fetches ≥ 30 published articles from the public Zendesk API (`per_page=100`, `draft == false`), removes non-content HTML tags (`script`, `style`, `nav`, `footer`, `iframe`), converts HTML to clean Markdown preserving headings/links/code blocks, and prepends `Article URL` and `Updated At` metadata for accurate citations.
* **Chunking Strategy:** Each article is uploaded as a complete, standalone Markdown file via the **Gemini File API** so the platform indexes the full document context without splitting instructions mid-step. For logging and visibility, chunk counts are estimated locally using a baseline of **~800 tokens (~3,200 characters) per chunk**.
* **Delta Detection:** Computes a `SHA-256` hash of each normalized Markdown article and compares it against `data/state.json`. Unchanged articles are `skipped`; new (`added`) and modified (`updated`) articles are uploaded (deleting the old Gemini file when updated). Because Gemini File API stores files for 48 hours, the 24-hour daily schedule keeps the knowledge base active.

## 4. Daily Job Logs

* Scheduled via **GitHub Actions** (`.github/workflows/daily.yml`) running once daily at `00:00 UTC` (07:00 ICT).
* Each run builds the `Dockerfile`, mounts `./data`, executes `main.py`, logs `added`, `updated`, and `skipped` counts, and commits the updated `data/state.json`.
* **Latest Job Run / Logs:** https://github.com/VietDung922003/kb-sync-bot/actions

## 5. Assistant Sanity Check

System prompt used verbatim in Google AI Studio:

> You are OptiBot, the customer-support bot for OptiSigns.com.
> Tone: helpful, factual, concise.
> Only answer using the uploaded docs.
> Max 5 bullet points; else link to the doc.
> Cite up to 3 "Article URL:" lines per reply.

<img width="1226" height="637" alt="image" src="https://github.com/user-attachments/assets/0e85c37b-75a4-402a-9d5f-98015ec6b201" />
