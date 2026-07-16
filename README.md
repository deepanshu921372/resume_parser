# AI Resume Screener

An AI-powered resume screener that ranks candidates against a job description using LLMs and structured Pydantic outputs.

Given a folder of resumes (PDF or DOCX) and a job description, it:
- Extracts structured data from each resume (skills, experience, education, projects)
- Extracts structured data from the JD (required skills, preferred skills, min experience, responsibilities)
- Scores each candidate 0–100 against the JD
- Explains matching skills, missing skills, whether the experience requirement is met, and a short verdict
- Ranks the Top 2 and Worst 2 candidates automatically

## Stack

- **Python 3.13**
- **Groq API** (`llama-3.3-70b-versatile`) for the LLM calls
- **Pydantic** for strict, typed JSON output from the LLM
- **pypdf** and **python-docx** to read PDF and Word resumes
- **Rich** for a live progress bar in the terminal
- **uv** for dependency management

## Project structure

```
.
├── resume_parser_final.py       # main script (polished version)
├── resume_parsing.py            # earlier iteration
├── assets/
│   ├── resumes/                 # PDF/DOCX resumes to score
│   └── job_description/         # sample job descriptions
├── pyproject.toml
├── uv.lock
├── .env.example                 # copy to .env and fill in your key
└── .gitignore
```

## Setup

1. Clone the repo:
   ```bash
   git clone https://github.com/deepanshu921372/resume_parser.git
   cd resume_parser
   ```

2. Install dependencies with uv:
   ```bash
   uv sync
   ```
   Or with pip:
   ```bash
   pip install groq pydantic pypdf python-docx python-dotenv rich
   ```

3. Copy the env template and add your key:
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and paste your Groq API key. Get a free key at https://console.groq.com.

## Usage

Drop resume files (`.pdf` or `.docx`) into `assets/resumes/` and run:

```bash
python resume_parser_final.py
```

You'll see a live progress bar for each resume, followed by the score, matching/missing skills, whether experience is met, and a verdict — plus a Top 2 / Worst 2 ranking at the end.

## How it works

1. **JD extraction** — a Pydantic schema (`JobD`) is passed to the LLM alongside the JD text. The LLM must return JSON matching that schema.
2. **Resume parsing** — each resume's text is extracted with pypdf/python-docx, then passed to the LLM with a `Resume` schema. This handles varied resume formats and section names.
3. **Scoring** — the parsed resume and parsed JD are sent to the LLM with a `MatchResult` schema containing a score and structured `MatchDetails` (matching skills, missing skills, experience met, verdict).
4. **Ranking** — results are sorted by score; Top 2 and Worst 2 are printed.

Pydantic + Groq's JSON mode is what makes the output reliable — no fragile string parsing, no "sometimes it works."

## Notes

- `.env` is gitignored — never commit your API key.
- Resumes in `assets/resumes/` are synthetic samples generated for testing at different match levels.
