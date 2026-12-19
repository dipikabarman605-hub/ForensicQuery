# ForensicQuery — Evidence-Grounded Investigative Assistant

A clean, interactive Streamlit web app powered by the official `google-genai` SDK (`gemini-3.5-flash-lite`) that answers investigative questions strictly from provided evidence documents in a **single `generate_content` call** — no vector database or embeddings required.

## Key Features

- **User-Provided & Local Evidence Support**:
  - Automatically reads any existing files placed inside `./evidence/` (`.txt`, `.md`, `.csv`, `.json`, `.log`, `.tsv`). No dummy files are created.
  - Built-in **Upload & Add Evidence** tab lets users upload files or paste raw reports (multi-document bundles using `[DOC-01 | TITLE]` headers are split automatically).
  - One-click **Sample Case (FQ-2026-884)** button loads the 5-document test case in memory for immediate testing.
- **Single-Pass Grounded Reasoning**:
  - Sends the full text of all active evidence documents together in one `gemini-2.5-flash` call (`temperature=0.0`).
  - Uses Pydantic structured outputs (`abstained`, `answer`, `citations`, `exact_excerpts`).
- **Strict Abstention & Verbatim Verification**:
  - If the evidence does not explicitly confirm the answer, returns `abstained=True` with an amber warning banner (`Insufficient Evidence — Abstained`).
  - Every returned excerpt is checked verbatim against the active evidence corpus and highlighted inline inside expandable source document viewers.
- **Bold, Interactive UI**:
  - High-contrast midnight-cobalt theme with clickable sample test questions, citation badges, highlighted verbatim quotes, expandable document inspection, raw JSON output toggle, and session query history.

## Project Structure

```text
forensic-query/
├── .streamlit/
│   └── config.toml      # Bold dark theme configuration
├── app.py               # Interactive Streamlit UI
├── forensic_engine.py   # Evidence loader, parser, verifier & Gemini client
├── requirements.txt     # Python dependencies
└── README.md            # Setup & run instructions
```

## Setup & Run Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your Gemini API key** (or paste it directly in the app sidebar):
   - Windows PowerShell:
     ```powershell
     $env:GEMINI_API_KEY="YOUR_API_KEY"
     ```
   - macOS / Linux:
     ```bash
     export GEMINI_API_KEY="YOUR_API_KEY"
     ```

3. **Optional — Add evidence files locally**:
   Create an `./evidence/` folder next to `app.py` and place your `DOC-01`–`DOC-05` text/log/csv/md files inside it. You can also upload or paste evidence directly inside the web app.

4. **Launch ForensicQuery**:
   ```bash
   streamlit run app.py
   ```

## Built-In Sample Test Questions

1. *Who entered Cold Storage Vault B while the cameras were offline?*
2. *How do we know the briefcase Priya Nair saw was the missing Cryo-Case?*
3. *Who coordinated the camera outage and how?*
4. *What license plate or car model did Dr. Ananya Rao escape in?* *(Tests abstention)*
