# Day 16 — Application Design and Architecture

## Project Information

- **Project:** College FAQ Helper
- **Project owner:** S.M. Sanjay
- **Selected build route:** Google Antigravity-assisted development
- **Teacher approval:** Pending
- **Peer review:** Pending
- **Implementation and actual testing:** Pending

All implementation items, routes, walkthroughs, and tests in this document are planned designs and have not yet been built or executed.

---

## 1. Complete Application Architecture

The College FAQ Helper uses a lightweight, modular Python and Flask architecture designed for clarity, safety, and free-tier operation:

- **Backend & Web Server:** Python with **Flask** serving both the HTML interface and a JSON API endpoint.
- **Knowledge Source:** Plain Markdown file (`data/faq.md`) containing approved (or clearly labelled demonstration) college FAQ sections separated by `##` headings. No database is used.
- **Retrieval (R in RAG):** Simple word-matching retrieval in Python (`faq.py`) that compares words in the user's question against the headings and text of `data/faq.md` to select the single most relevant section (or return no match).
- **Generation (AG in RAG):** Retrieval-Augmented Generation via the **Gemini API** (`google-genai`), sending *only* the matched FAQ section as context and instructing the model to reply strictly from that section or return `UNKNOWN`.
- **Frontend:** Server-rendered Jinja2 HTML (`templates/index.html`) styled with plain CSS (`static/style.css`). No React, JavaScript frameworks, or unnecessary dependencies are included.

---

## 2. Architecture Diagram

```text
+------------------+       GET / or POST /       +---------------------------+
|                  |  ------------------------>  |                           |
|  Student / User  |       POST /api/ask         |    Flask App (app.py)     |
|    (Browser)     |  <------------------------  |   & Health (GET /health)  |
|                  |     HTML or JSON reply      |                           |
+------------------+                             +-------------+-------------+
                                                               |
                                                               v
                                                 +---------------------------+
                                                 |  Service Layer            |
                                                 |  (service.py)             |
                                                 |  - Original len <= 300    |
                                                 |  - Trim only for empty    |
                                                 |  - Coordinate RAG & rules |
                                                 +--+----------+----------+--+
                                                    |          |          |
                      +-----------------------------+          |          +-----------------------------+
                      v                                        v                                        v
        +---------------------------+            +---------------------------+            +---------------------------+
        |  Rate Limiter             |            |  FAQ Retriever (faq.py)   |            |  Gemini Client (ai.py)    |
        |  (limiter.py)             |            |  - Parse ## sections      |            |  - Read GEMINI_API_KEY    |
        |  - Configurable AI call   |            |  - Simple word matching   |            |    from .env / env vars   |
        |    limit assumption       |            |  - Return match or None   |            |  - Grounded prompt (only  |
        +---------------------------+            +-------------+-------------+            |    matched section)       |
                                                               |                          |  - Timeout leaving time   |
                                                               v                          |    for fallback (<= 10s)  |
                                                 +---------------------------+            +-------------+-------------+
                                                 |  Approved FAQ Data        |                          |
                                                 |  (data/faq.md)            |                          v
                                                 +---------------------------+            +---------------------------+
                                                                                          |  External Gemini API      |
                                                                                          +---------------------------+
```

---

## 3. Application Flow

1. The user enters a question in the web form (or sends JSON to `POST /api/ask`).
2. Flask passes the raw input to the validation logic in `service.py`.
3. Validation applies two distinct checks:
   - Check whitespace-trimmed text (`question.strip() == ""`) to reject empty or whitespace-only questions.
   - Check the **original input** length, including spaces (`len(question) > 300`), to reject questions exceeding 300 characters.
   - Rejected inputs receive a clear validation message (`mode="error"`, `ok=false`) without calling `faq.py` or `ai.py`.
4. For valid questions, `faq.py` searches `data/faq.md` for the single most relevant FAQ section using simple word matching.
5. If **no relevant section** is found, the AI is **not called**.
6. The application returns the exact fallback message:
   `"I do not know. Please contact the college office."` (`mode="unknown"`, `source=null`).
7. If a **relevant section is found**, `service.py` checks `limiter.py` and calls `ai.py` to generate a short English answer using **only** that matched FAQ section.
   - If the AI determines that the matched FAQ section does not actually contain the requested information (for example, returning `UNKNOWN`), `service.py` returns the exact unknown-question fallback `"I do not know. Please contact the college office."` (`mode="unknown"`, `source=null`) rather than inventing an answer.
8. If the **AI service fails** (network error, API error, timeout, missing key, or rate limit reached), `service.py` displays the relevant approved FAQ text directly (`mode="faq_fallback"`).
9. The UI (or JSON response) displays the answer and the relevant source FAQ heading when available.

---

## 4. File Responsibilities

| File / Directory | Planned Responsibility |
| --- | --- |
| `app.py` | Flask application entry point. Defines `GET/POST /`, `POST /api/ask`, and `GET /health`. Parses form or JSON requests, calls `service.py`, and renders HTML or returns JSON responses. |
| `service.py` | Application coordinator. Validates input (whitespace trimming for empty check; original length including spaces for the 300-character limit), runs FAQ retrieval, checks the rate limiter, invokes the AI client, converts `UNKNOWN` AI replies into the exact fallback message, and returns raw FAQ text when the AI is unavailable. |
| `faq.py` | Reads `data/faq.md`, splits it into sections by `## ` headings, normalizes words, and performs simple word-matching retrieval to return the best `(heading, text)` pair or a no-match result (`None`). |
| `ai.py` | Gemini API wrapper using `google-genai`. Reads `GEMINI_API_KEY` from `.env` or environment variables outside the repo, sends a strictly grounded prompt containing only the matched FAQ section, enforces a planned timeout leaving buffer inside the 10-second target, and surfaces failures cleanly. |
| `limiter.py` | Configurable in-memory rate limiter for Gemini API calls. Prevents excessive requests and protects free-tier quota; when a limit is hit, signals `service.py` to use the direct FAQ fallback. |
| `data/faq.md` | Plain Markdown dataset containing approved (or clearly labelled demonstration) college FAQ sections organized under `##` headings. |
| `templates/index.html` | Simple English web interface with the question form, submit button, response box, source heading display, and distinct styling hooks for normal answers, unknown fallback, and validation errors. |
| `static/style.css` | Stylesheet for layout and response states (`.reply`, `.reply.unknown`, `.reply.error`, `.source`, `.note`). |
| `tests/` | Planned automated test suite covering R1–R6 and U1–U4 using Flask's test client and mocked/simulated AI failure scenarios. *(Not implemented or run yet.)* |

---

## 5. Web Routes and API Response Fields

### Web Routes

| Route | Methods | Purpose | Response Format |
| --- | --- | --- | --- |
| `/` | `GET`, `POST` | Displays the question form (`GET`) and processes submitted form questions (`POST`). | Rendered HTML (`templates/index.html`) |
| `/api/ask` | `POST` | Accepts JSON `{"question": "..."}` and returns structured answer details. Returns HTTP `200` for valid requests and HTTP `400` for validation errors. | JSON (`ok`, `answer`, `source`, `mode`) |
| `/health` | `GET` | Confirms the web application is running. | HTTP `200` with JSON `{"status": "ok"}` |

### API Response Fields (`/api/ask` and `service.py` result)

| Field | Type | Description |
| --- | --- | --- |
| `ok` | boolean | `true` when input validation passed and a valid FAQ, AI, or unknown-fallback response was produced; `false` when input validation rejected the question. |
| `answer` | string | The user-facing message: grounded AI answer, direct approved FAQ text (on AI failure/rate limit), exact unknown fallback (`"I do not know. Please contact the college office."`), or validation error message. |
| `source` | string or `null` | The matched FAQ `##` heading when an answer comes from a matched section (`mode="ai"` or `mode="faq_fallback"`), or `null` when invalid or unknown. |
| `mode` | string | Indicates how the response was produced: `"ai"`, `"faq_fallback"`, `"unknown"`, or `"error"`. |

---

## 6. Requirement Mapping (R1–R6)

| Requirement | Summary | Design Mapping |
| --- | --- | --- |
| **R1** | Reject empty/whitespace-only input; accept up to 300 characters and reject 301+; no AI/chatbot request on rejected input. | `service.py` checks `question.strip() == ""` for empty input and `len(question) > 300` on the original input (including spaces). Rejected inputs return `ok=False`, `mode="error"`, skipping `faq.py` and `ai.py`. |
| **R2** | Ground answers only in approved FAQ text, display source heading, target `<= 10s` and `>= 8/10` accuracy. | `faq.py` retrieves one section from `data/faq.md`; `ai.py` receives only that section with an explicit timeout leaving room for retrieval and fallback within 10s; `source` holds the heading. |
| **R3** | Return `"I do not know. Please contact the college office."` when the FAQ cannot answer. | Returned by `service.py` (`mode="unknown"`, `source=None`) both when `faq.py` returns no match and when a matched section lacks the specific requested detail (`UNKNOWN`). |
| **R4** | Display relevant approved FAQ text if AI service is unavailable. | When `ai.py` times out, errors, lacks a key, or `limiter.py` blocks the call, `service.py` returns the matched FAQ text directly (`mode="faq_fallback"`) with its `source` heading. |
| **R5** | Keep API keys out of source code and GitHub. | `GEMINI_API_KEY` is stored in `.env` (listed in `.gitignore`) or host environment variables and read at runtime by `ai.py` without logging or exposing it. |
| **R6** | `/health` endpoint returns `{"status": "ok"}`. | `GET /health` in `app.py` returns HTTP `200` and `{"status": "ok"}`. |

---

## 7. Unit Mapping (U1–U4)

Units are planned for sequential implementation (**U1 → U2 → U3 → U4**) using the Bolt Cycle (Plan → Build → Test → Review → Save):

| Unit | Planned Day | Planned Files | What It Delivers |
| --- | --- | --- | --- |
| **U1** | Day 17 | `app.py`, `service.py`, `templates/index.html`, `static/style.css`, `tests/` | Web page form, whitespace-trimmed empty check, original-length `<= 300` validation, and `GET /health`. |
| **U2** | Day 18 | `faq.py`, `data/faq.md`, `tests/` | Markdown FAQ parser and simple word-matching retriever returning `(heading, text)` or no match (`None`). |
| **U3** | Day 19 | `ai.py`, `service.py`, `tests/` | Grounded Gemini API integration using only the matched section, `UNKNOWN` handling, timeout budget, and `.env` key protection. |
| **U4** | Day 20 | `limiter.py`, `service.py`, `app.py`, `templates/index.html`, `tests/` | Exact unknown-question fallback, AI-failure direct FAQ fallback, configurable rate limiting, `/api/ask`, and scope verification. |

---

## 8. Design Decisions and Reasons

1. **Python + Flask with server-rendered templates (no React or database):** Keeps the codebase small, easy for beginners to explain line by line, and aligned with `docs/intent.md` and free-tool constraints.
2. **Simple word-matching retrieval before calling Gemini:** Avoids sending the entire FAQ or ungrounded prompts to the LLM; reduces token usage and prevents the AI from answering off-topic questions.
3. **Strict length check on original input + trim check for emptiness:** Enforces R1 accurately so trailing/leading spaces cannot sneak past the 300-character limit while whitespace-only submissions are still rejected as empty.
4. **Two-stage unknown-question protection:** Even if `faq.py` matches a heading by keyword (for example, matching `"Library Timing"` for a question about library late-book fines), `ai.py` must reply `UNKNOWN` if the matched text does not answer the question, and `service.py` converts that into the exact `"I do not know. Please contact the college office."` fallback instead of letting the AI guess.
5. **AI timeout inside the 10-second overall budget:** Planning a shorter AI timeout (for example, 6–8 seconds) ensures local retrieval, timeout handling, and direct FAQ fallback still finish within the 10-second target from `docs/intent.md` and `docs/requirements.md`.
6. **Configurable rate-limit assumption:** Keeping the exact calls-per-window threshold configurable in `limiter.py` avoids guessing an arbitrary limit before implementation and testing.

---

## 9. Security, Rate Limiting, and Failure Handling

### API-Key Protection (R5)

- `GEMINI_API_KEY` is stored only in `.env` (already excluded via `.gitignore`) or runtime environment variables.
- No API key, token, or secret may appear in Python files, HTML templates, CSS, `docs/`, or Git commits.
- User-facing errors and logs never print the API key or raw SDK exception internals.

### Rate Limiting and AI Call Control

- `limiter.py` tracks recent AI requests using a configurable limit (kept as a configurable assumption until implementation, e.g., via environment or config constant).
- Invalid questions (empty or `> 300` characters) and unmatched questions never reach the AI or consume rate-limit quota.
- If the rate limit is exceeded for a valid matched question, `service.py` degrades gracefully to `mode="faq_fallback"` and displays the matched FAQ text directly.

### Failure Handling Summary

| Condition | AI Called? | `mode` | User-Facing Result |
| --- | --- | --- | --- |
| Empty / whitespace-only or `> 300` original chars | No | `"error"` | Validation message (`ok=false`) |
| No FAQ section matched | No | `"unknown"` | `"I do not know. Please contact the college office."` |
| Matched section lacks the requested detail (`UNKNOWN`) | Yes | `"unknown"` | `"I do not know. Please contact the college office."` |
| AI error, timeout, missing key, or rate limit hit | Attempted or skipped | `"faq_fallback"` | Exact matched FAQ text + `source` heading |
| Valid grounded AI answer | Yes | `"ai"` | Short grounded AI answer + `source` heading |

---

## 10. Project Scope and Assumptions

### In Scope (Preserved)

- Simple English web-based chatbot covering the 8 approved topics: College timings, Library timings, Attendance rules, Examinations and hall tickets, Fee information, Hostel rules, Certificate procedures, and Campus directions.
- `GET/POST /`, `POST /api/ask`, and `GET /health`.

### Out of Scope (Preserved)

- Login and registration, student records, online fee payments, voice assistance, regional language support, general-purpose AI questions, databases, and frontend frameworks.
- No personal user data is collected or stored.

### Assumptions

- Character count uses Python `len(question)` on the original input (Unicode characters, including spaces); empty detection checks `question.strip() == ""`.
- The AI timeout is planned below 10 seconds (for example, 6–8 seconds) so retrieval plus fallback completes within the 10-second response target.
- The rate-limit threshold in `limiter.py` remains a configurable assumption until implementation in U4.
- `data/faq.md` contains approved or clearly labelled demonstration sections using `##` headings.
- All performance and accuracy targets (`<= 10s`, `>= 8/10` matches) are planned criteria pending U1–U4 implementation and testing.

---

## 11. Planned Architecture Walkthrough (4 Scenarios)

### Scenario A: Known Library Question (`"When does the library open?"`)

1. `app.py` receives the question (`len` = 29, trimmed non-empty).
2. `service.py` validates input and calls `faq.py`.
3. `faq.py` matches `## Library Timing` in `data/faq.md`.
4. `limiter.py` allows the AI call; `ai.py` sends only the `Library Timing` text and question to Gemini within the planned timeout.
5. Gemini returns a short grounded answer; `service.py` returns `ok=True`, `mode="ai"`, `source="Library Timing"`, and the answer.
6. `templates/index.html` (or `/api/ask`) displays the answer and `"Library Timing"` source heading.

### Scenario B: Unknown Cricket Question (`"Who won yesterday's cricket match?"`)

1. `app.py` receives the question (`len` = 34, trimmed non-empty).
2. `service.py` validates input and calls `faq.py`.
3. `faq.py` finds no matching college FAQ section and returns `None`.
4. `service.py` does **not** call `ai.py` or consume rate-limit quota.
5. `service.py` returns `ok=True`, `mode="unknown"`, `source=None`, and `answer="I do not know. Please contact the college office."`.
6. *(Note: Even if a broad keyword accidentally matched a section—such as `"What is the fine for a late library book?"` matching `## Library Timing`—`ai.py` replies `UNKNOWN` and `service.py` returns the exact same `"I do not know. Please contact the college office."` message without inventing an answer.)*

### Scenario C: Empty Input (`""` or `"   "`)

1. `app.py` receives `""` or whitespace-only `"   "`.
2. `service.py` checks `question.strip() == ""` and rejects it immediately.
3. Neither `faq.py` nor `ai.py` is called.
4. `service.py` returns `ok=False`, `mode="error"`, `source=None`, and a clear validation message (`HTTP 400` on `/api/ask`, validation notice on `/`).

### Scenario D: AI Service Unavailable (Matched Question During API Failure / Timeout)

1. The user submits `"When does the library open?"` while the Gemini API is unreachable, times out before the 10-second budget, or `GEMINI_API_KEY` is missing.
2. `service.py` validates input and `faq.py` matches `## Library Timing`.
3. `ai.py` fails or times out cleanly without crashing or exposing secrets.
4. `service.py` catches the failure and returns `ok=True`, `mode="faq_fallback"`, `source="Library Timing"`, and the exact `Library Timing` text from `data/faq.md`.
5. The user still receives reliable college information within the 10-second target.

---

## 12. Build Route

- **Selected build route:** Google Antigravity-assisted development.
- Implementation will proceed unit by unit (**U1 → U2 → U3 → U4**) using the Bolt Cycle (`Plan → Build → Test → Review → Save`), with human review, `docs/ai-use.md` updates, and honest test recording at every unit before any commit or push.
