# Day 15 — Units of Work and Bolts

## Project Information

- Project owner: S.M. Sanjay
- Teacher approval: Pending
- Peer review: Pending
- Implementation status: Pending
- Actual testing status: Pending

All tests in this document are planned tests, not completed results.

## Summary

| Unit ID | What it builds | Requirement IDs | Planned Day | Done When |
| --- | --- | --- | --- | --- |
| U1 | Web page, input validation and health endpoint | R1, R6 | Day 17 | Validated question input and a working `/health` endpoint are complete. |
| U2 | Relevant FAQ section matching | R2 | Day 18 | Approved FAQ sections are matched correctly, with a no-match result when no relevant section exists. |
| U3 | Grounded AI answers and API-key protection | R2, R5 | Day 19 | Answers use only the selected approved FAQ section, include its heading, and API keys remain protected. |
| U4 | Unknown-question, AI-failure and application-limit handling | R3, R4 | Day 20 | Exact fallback handling, approved FAQ fallback text, and scope limits are complete. |

## Build Order

The units must be built sequentially:

**U1 → U2 → U3 → U4**

## Bolt Cycle

Each unit follows this cycle:

1. **Plan:** Confirm the unit’s requirements, tasks, dependencies, completion criteria, and planned tests.
2. **Build:** Implement only the tasks assigned to that unit.
3. **Test:** Run the planned pass tests and compare the actual results with the expected results.
4. **Review:** Have a human review the implementation, tests, scope, safety, and documentation.
5. **Save:** Save only the approved changes to the project.

A unit is not complete until its build has passed the planned tests and received human review.

---

## U1 — Web Page, Input Validation and Health Endpoint

- **Requirement IDs:** R1, R6
- **Planned development day:** Day 17
- **Build order:** 1 of 4

### Tasks to complete

- Create a simple English web page for entering a college FAQ question.
- Add a clear display area for chatbot responses.
- Validate empty and whitespace-only input.
- Enforce a maximum question length of 300 characters.
- Prevent a chatbot request when input validation fails.
- Add a `/health` endpoint.
- Return JSON status `ok` from `/health`.
- Keep the interface limited to the approved project scope.

### Dependencies

- None. This is the first unit in the build order.
- The approved project scope and exact fallback message from `docs/intent.md` must remain available for later units.

### Measurable completion criteria

- Empty and whitespace-only input are rejected.
- Exactly 300 characters are accepted.
- 301 characters are rejected.
- Rejected input does not trigger a chatbot request.
- A `GET /health` request returns HTTP 200 and:
  ```json
  {"status":"ok"}
  ```
- The web page provides a visible question input and response area.

### Planned pass tests

#### R1 test

1. Submit empty input.
2. Submit whitespace-only input.
3. Submit a question containing exactly 300 characters.
4. Submit a question containing 301 characters.

**Expected results**

- Empty and whitespace-only input receive a clear validation message.
- The 300-character question is accepted.
- The 301-character question is rejected.
- No chatbot request is made for rejected input.

#### R6 test

Send an HTTP `GET` request to `/health`.

**Expected results**

- The response status is HTTP 200.
- The response is JSON with:
  ```json
  {"status":"ok"}
  ```

### Proposed GitHub issue title

**U1 — Build web page, input validation and health endpoint**

### Proposed GitHub issue description

Implement U1 for the College FAQ Helper.

This unit must:

- Create a simple English web page with question input and response output.
- Reject empty and whitespace-only input.
- Accept exactly 300 characters and reject 301 characters.
- Prevent chatbot requests for rejected input.
- Add `GET /health`.
- Return HTTP 200 with `{"status":"ok"}`.

Planned acceptance tests:

- Empty input is rejected with a clear validation message.
- Whitespace-only input is rejected.
- A 300-character question is accepted.
- A 301-character question is rejected.
- Rejected input does not trigger a chatbot request.
- `/health` returns HTTP 200 and JSON `{"status":"ok"}`.

All tests are planned tests. Implementation and actual testing remain pending. Teacher approval and peer review are pending.

---

## U2 — Find the Relevant FAQ Section

- **Requirement IDs:** R2
- **Planned development day:** Day 18
- **Build order:** 2 of 4

### Tasks to complete

- Use only approved or clearly labelled demonstration FAQ information.
- Identify the FAQ section relevant to a submitted question.
- Return the relevant FAQ heading.
- If no relevant FAQ section is found, return a no-match result rather than selecting an unrelated section.
- Keep the matching process limited to the supported topics.
- Preserve the 10-second response target.
- Do not invent college rules.

### Dependencies

- U1 must provide validated question input and a response display.
- Approved FAQ information and its section headings must be available before testing.

### Measurable completion criteria

- At least 8 of 10 planned test questions correctly identify their relevant FAQ section.
- The relevant FAQ heading is returned for each successfully identified question.
- If no relevant FAQ section exists, the result is a no-match result rather than an unrelated section.
- No supported-topic question is matched to a section that is not relevant.
- Section matching completes within 10 seconds for every planned test answer.
- The matching process uses only approved FAQ information.

### Planned pass tests

Run 10 planned test questions covering the supported topics:

- College timings
- Library timings
- Attendance rules
- Examinations and hall tickets
- Fee information
- Hostel rules
- Certificate procedures
- Campus directions

Compare each result with the approved FAQ heading.

**Expected results**

- At least 8 of the 10 questions correctly identify the relevant FAQ section.
- Each correct result includes the relevant FAQ heading.
- Every result completes within 10 seconds.
- A question with no relevant approved FAQ section returns a no-match result.
- No unrelated FAQ section is selected.
- No college rule is invented.
- No general-purpose AI knowledge is used to select a FAQ section.

### Proposed GitHub issue title

**U2 — Find the relevant FAQ section**

### Proposed GitHub issue description

Implement U2 for the College FAQ Helper.

This unit must:

- Accept validated questions from U1.
- Select the relevant section from approved or clearly labelled demonstration FAQ information.
- Return the relevant FAQ heading.
- Return a no-match result when no relevant FAQ section is found instead of selecting an unrelated section.
- Limit section selection to the supported topics.
- Complete each planned test answer within 10 seconds.
- Never invent a college rule.

Planned acceptance test:

- Run 10 planned questions covering the supported topics.
- Compare the selected section with the approved FAQ heading.
- At least 8 of 10 questions must identify the correct section.
- Every answer must complete within 10 seconds.
- A question with no relevant section must return a no-match result.
- No unrelated section may be selected.

All tests are planned tests. Implementation and actual testing remain pending. Teacher approval and peer review are pending.

---

## U3 — Generate Grounded AI Answers and Protect API Keys

- **Requirement IDs:** R2, R5
- **Planned development day:** Day 19
- **Build order:** 3 of 4

### Tasks to complete

- Use the FAQ section selected by U2 as the only source for AI answer generation.
- Generate a short English answer from that selected FAQ section.
- Include the relevant source FAQ heading in the answer.
- Refuse to use general-purpose AI knowledge for college rules.
- Supply API keys through protected configuration outside source code and GitHub.
- Ensure API keys do not appear in source code, GitHub files, commits, or documentation.
- Preserve the 10-second response target.

### Dependencies

- U1 must provide validated question input.
- U2 must identify the relevant FAQ section.
- Approved FAQ text and a protected configuration mechanism must be available.

### Measurable completion criteria

- Every planned grounded answer is generated from the selected approved FAQ section.
- The relevant source FAQ heading is included.
- No planned answer invents a college rule.
- No planned answer relies on general-purpose AI knowledge.
- Every planned answer completes within 10 seconds.
- API-key review finds no key or key-like secret in source code or GitHub content.
- Required API keys are supplied only through protected configuration outside the repository.

### Planned pass tests

#### Grounded-answer test

Run 10 planned test questions covering the supported topics and compare each answer with the approved FAQ text.

**Expected results**

- Every answer is based only on the selected approved FAQ section.
- The relevant FAQ heading is shown.
- Every answer completes within 10 seconds.
- At least 8 of 10 questions identify the correct FAQ section.
- No college rule is invented.
- No general-purpose AI knowledge is used.

#### API-key protection test

Review source-code files and GitHub repository contents for API-key values and key-like secrets.

**Expected results**

- No API key or secret appears in source code.
- No API key or secret appears in GitHub repository files, commits, or documentation.
- Required keys are supplied through protected configuration outside the repository.

### Proposed GitHub issue title

**U3 — Generate grounded AI answers and protect API keys**

### Proposed GitHub issue description

Implement U3 for the College FAQ Helper.

This unit must:

- Use only the FAQ section selected by U2 as the source for AI answer generation.
- Generate short English answers from approved FAQ text.
- Include the relevant source FAQ heading.
- Never invent a college rule or use general-purpose AI knowledge for college facts.
- Keep responses within the 10-second target.
- Keep API keys out of source code and GitHub.
- Supply required keys through protected configuration outside the repository.

Planned acceptance tests:

- Run 10 planned questions covering the supported topics.
- Compare answers with approved FAQ text.
- Verify the relevant source heading is included.
- Verify at least 8 of 10 questions identify the correct FAQ section.
- Verify no answer invents a college rule.
- Review source code and GitHub content for API keys or key-like secrets.
- Verify no key is exposed.

All tests are planned tests. Implementation and actual testing remain pending. Teacher approval and peer review are pending.

---

## U4 — Handle Unknown Questions, AI Failures and Application Limits

- **Requirement IDs:** R3, R4
- **Planned development day:** Day 20
- **Build order:** 4 of 4

### Tasks to complete

- Receive U2’s no-match result and use it to determine that the exact user-facing fallback is required.
- Return the exact fallback message:
  `"I do not know. Please contact the college office."`
- Apply the fallback to supported-topic questions with missing FAQ information.
- Apply the same fallback to general-purpose questions outside the supported scope.
- Detect when the AI service is unavailable.
- Display the relevant approved FAQ text when the AI service cannot generate an answer.
- Avoid empty responses and unexplained technical errors.
- Keep the application within the approved scope:
  - No login or registration
  - No student records
  - No online fee payments
  - No voice assistance
  - No regional-language support
  - No general-purpose AI questions
- Do not collect personal data.
- Use only approved or clearly labelled demonstration FAQ information.

### Dependencies

- U1 must provide validated input and response display.
- U2 must identify the relevant FAQ section or return a no-match result.
- U3 must provide grounded answer generation and protected API-key handling.
- Approved FAQ text must remain available when the AI service is unavailable.

### Measurable completion criteria

- Unknown supported-topic questions return the exact fallback message with no added wording.
- General-purpose questions return the exact fallback message with no added wording.
- U2 no-match results cause the exact user-facing fallback to be shown.
- AI-service failure displays the exact relevant approved FAQ text.
- AI-service failure does not invent an answer.
- No unsupported feature is added.
- No personal data is collected.
- Only approved or clearly labelled demonstration FAQ information is used.

### Planned pass tests

#### Unknown-question test

1. Submit a supported-topic question that is not answered by the approved FAQ.
2. Submit a general-purpose question outside the supported scope.

**Expected results**

- Both responses are exactly:
  `"I do not know. Please contact the college office."`
- No extra words, punctuation, or alternate wording are added.

#### U2 no-match handoff test

Submit a question for which U2 returns a no-match result.

**Expected results**

- U4 shows the exact user-facing fallback:
  `"I do not know. Please contact the college office."`
- No unrelated FAQ section is selected.

#### AI-service failure test

1. Choose a supported question with an answer in the approved FAQ.
2. Simulate an unavailable AI service.
3. Submit the question.

**Expected results**

- The relevant approved FAQ text is displayed.
- The displayed text is the exact relevant FAQ text.
- No AI-generated answer is invented.
- No empty response or unexplained technical error is shown.

#### Application-limit review

Review the implemented application against the project scope and limits.

**Expected results**

- No login or registration is added.
- No student records are added.
- No online fee-payment feature is added.
- No voice assistance is added.
- No regional-language support is added.
- No general-purpose AI question feature is added.
- No personal data is collected.
- Only approved or clearly labelled demonstration FAQ information is used.

### Proposed GitHub issue title

**U4 — Handle unknown questions, AI failures and application limits**

### Proposed GitHub issue description

Implement U4 for the College FAQ Helper.

This unit must:

- Receive U2’s no-match result and show the exact fallback message:
  `"I do not know. Please contact the college office."`
- Apply this fallback to both missing supported-topic information and general-purpose questions.
- When the AI service is unavailable, display the relevant approved FAQ text.
- Never invent an answer during an AI-service failure.
- Keep the application within the approved scope.
- Do not collect personal data.
- Use only approved or clearly labelled demonstration FAQ information.

Planned acceptance tests:

- An unanswered supported-topic question returns the exact fallback message.
- A general-purpose question returns the exact fallback message.
- A U2 no-match result causes the exact fallback message to be shown.
- No extra wording or punctuation is added to the fallback.
- An AI-service failure displays the exact relevant approved FAQ text.
- No invented answer or unexplained technical error is shown.
- Scope and limit review confirms that unsupported features are absent.

All tests are planned tests. Implementation and actual testing remain pending. Teacher approval and peer review are pending.

---

## Assumptions

- A character is counted as one Unicode character, with spaces counted as characters.
- “Empty input” includes whitespace-only input.
- The 10-second response-time target applies to each planned test answer.
- The 10 test questions will be selected from the supported topics and compared with approved FAQ information.
- The relevant source FAQ heading must be displayed with the grounded answer.
- U2 returns a no-match result when no relevant approved FAQ section exists; U4 owns the user-facing fallback.
- “AI service unavailable” means the AI generation service cannot respond while approved FAQ data remains available.
- API-key protection testing will review repository source and GitHub content without exposing key values.
- Approved FAQ text and test questions will be supplied by the project owner before testing.
- The `/health` response is assumed to use JSON with a `status` field set to `ok`.
- The project will continue to use free tools and avoid personal-data collection.
- The project will use only approved or clearly labelled demonstration FAQ information.

## Project Scope Preserved

The units preserve the simple English web-based chatbot and the approved supported topics:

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

## Planned Success Measures

These remain planned acceptance criteria, not achieved test results:

- Provide an answer within 10 seconds.
- Correctly identify the FAQ section for at least 8 out of 10 test questions.
- Never invent college rules.
