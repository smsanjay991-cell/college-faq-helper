# Day 14 — Requirements and User Stories

## Project Information

- Project owner: S.M. Sanjay
- Teacher approval: Pending
- Peer review: Pending
- Implementation status: Pending
- Actual testing status: Pending

All tests in this document are planned tests, not completed results.

## Proposed Requirements

### R1 — Question input and validation

The chatbot must accept a question, reject empty or whitespace-only input, and enforce a maximum of 300 characters.

**Planned pass test**

1. Submit an empty input.
2. Submit whitespace-only input.
3. Submit a question containing exactly 300 characters.
4. Submit a question containing 301 characters.

**Expected results**

- Empty and whitespace-only inputs are rejected with a clear validation message.
- The 300-character question is accepted.
- The 301-character question is rejected.
- No chatbot request is made for rejected inputs.

### R2 — Approved FAQ grounding and source heading

Answers must be grounded only in approved college FAQ information and must identify the relevant source FAQ heading.

**Planned pass test**

Run 10 planned test questions covering the supported topics. Measure response time and compare each answer with the approved FAQ information.

**Expected results**

- Every answer is returned within 10 seconds.
- At least 8 of the 10 test questions correctly identify the relevant FAQ heading.
- Every answer matches the approved FAQ information.
- No college rule is invented.
- No answer is based on general-purpose AI knowledge outside the approved FAQ information.

### R3 — Exact unknown-question fallback

When the approved FAQ information cannot answer a question, the chatbot must return the exact fallback message from `docs/intent.md`:

"I do not know. Please contact the college office."

**Planned pass test**

Submit a supported-topic question that is not answered by the approved FAQ information, followed by a general-purpose question outside the supported scope.

**Expected results**

- Both responses contain exactly:
  `"I do not know. Please contact the college office."`
- The fallback has no additional words, punctuation, or alternate wording.

### R4 — FAQ text when the AI service is unavailable

When the AI service is unavailable, the chatbot must display the relevant approved FAQ text instead of failing or inventing an answer.

**Planned pass test**

1. Select a supported question whose answer exists in the approved FAQ.
2. Simulate an unavailable AI service.
3. Submit the question.

**Expected results**

- The chatbot remains available enough to display the relevant approved FAQ text.
- The displayed text is the exact relevant text from the approved FAQ.
- The chatbot does not invent an AI-generated answer.
- The chatbot does not display an empty response or an unexplained technical error.

### R5 — API key protection

API keys must never appear in source code or GitHub.

**Planned pass test**

Review all source-code files and the GitHub repository contents for API-key values and key-like secrets.

**Expected results**

- No API key or secret appears in any source-code file.
- No API key or secret appears in GitHub repository files, commits, or documentation.
- Any required key is supplied through protected configuration outside the repository.

### R6 — Health endpoint

A `/health` endpoint must return status `ok`.

**Planned pass test**

Send an HTTP `GET` request to `/health`.

**Expected results**

- The endpoint responds with HTTP status 200.
- The response is JSON with:
  ```json
  {"status":"ok"}
  ```

## Proposed User Stories

1. As a student, I want to ask the chatbot about college or library timings, so that I can get reliable information without asking friends or seniors.
2. As a faculty member, I want the chatbot to answer from approved FAQ information, so that I can direct students to consistent college information.
3. As a parent, I want unavailable FAQ information to use the exact college-office fallback, so that I know where to obtain authoritative help.

## Project Scope

The requirements preserve the simple English web-based chatbot scope and the approved supported topics:

- College timings
- Library timings
- Attendance rules
- Examinations and hall tickets
- Fee information
- Hostel rules
- Certificate procedures
- Campus directions

The following remain outside this version:

- Login and registration
- Student records
- Online fee payments
- Voice assistance
- Regional language support
- General-purpose AI questions

## Success Measures

These remain planned acceptance criteria, not completed results:

- Provide an answer within 10 seconds.
- Correctly identify the FAQ section for at least 8 out of 10 test questions.
- Never invent college rules.

## Assumptions

- A character is counted as one Unicode character, with spaces counted as characters.
- “Empty input” includes whitespace-only input.
- The source FAQ heading must be displayed as part of the answer.
- The 10-second response-time measure applies to each test answer.
- The 10 test questions will be selected from the supported topics and compared against approved FAQ information.
- “AI service unavailable” means the AI generation service cannot respond, while the approved FAQ data remains available.
- The `/health` response is assumed to use JSON with a `status` field set to `ok`.
- Approved FAQ text and test questions will be supplied by the project owner before testing.
- The API-key protection test will review repository source and GitHub content without exposing any key values.
