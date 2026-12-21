# Day 11 — AI Agent Review

## 1. AI Agent Definition and Agent Loop

An **AI agent** is a program that works toward a goal by using information, making a plan, using tools, checking its result, and asking for human approval when needed.

The agent loop in `agent_demo.py` has these steps:

1. Set a goal.
2. Look at each available day.
3. Use the tool function to find the free hours for that day.
4. Decide how many hours to plan.
5. Update the plan and the remaining hours.
6. Repeat until the goal is reached or all days are checked.
7. Check whether the goal was met.
8. Ask the human whether to save the plan.

The program is simple, but it follows the same basic pattern as a larger agent:

```text
Goal -> Plan -> Use tool -> Check result -> Ask for approval
```

## 2. Purpose of `agent_demo.py`

The purpose of `agent_demo.py` is to demonstrate a small planning agent with human approval.

The program:

- Sets a goal of 6 study hours.
- Uses a timetable of free hours from Monday to Saturday.
- Creates a study plan.
- Checks whether the 6-hour goal was met.
- Asks the user whether to save the plan.
- Writes the plan to `study_plan.txt` only when the user approves.

The program does not use an external AI model. It uses normal Python logic to make the plan.

## 3. Successful 6-Hour Study Plan

The successful plan is:

```text
Monday:    1 hour
Wednesday: 2 hours
Thursday:  1 hour
Saturday:  2 hours
```

The total is:

```text
1 + 2 + 1 + 2 = 6 hours
```

The program prints:

```text
Plan: {'Mon': 1, 'Wed': 2, 'Thu': 1, 'Sat': 2}
Check: goal met
```

The program reaches this result because:

- Monday has 1 free hour.
- Tuesday has 0 free hours.
- Wednesday has 2 free hours.
- Thursday has 1 free hour.
- Friday has 0 free hours.
- Saturday has 3 free hours, but the program uses at most 2 hours per day.

## 4. Human Approval Tests

The program asks:

```text
Save this plan? (yes/no)
```

The answer is changed to lowercase and extra spaces are removed before it is checked.

### Test: Enter `yes`

**Reported result:** The plan was saved to `study_plan.txt`.

**Observed behavior:**

- The program opened `study_plan.txt` in write mode.
- It wrote the plan as text.
- It printed `Saved to study_plan.txt`.

This test confirms that `yes` approves saving.

### Test: Enter `no`

**Reported result:** The plan was not saved.

**Observed behavior:**

- The program did not write a plan.
- It printed `Nothing saved. The person decides.`

This test confirms that `no` rejects saving.

Entering `no` does **not** delete a previously saved file. It only skips the save action. A file from an earlier run remains on disk unless another action deletes it.

## 5. Five-Point AI Code Review Checklist

Use this checklist when reviewing agent code:

1. **Goal:** Is the goal clear and easy to understand?
2. **Planning:** Does the code make a reasonable plan and update its progress correctly?
3. **Tools:** Does each tool function return the correct information for its input?
4. **Verification:** Does the code check whether the goal was actually met?
5. **Human approval:** Does the code ask a person before an important action, such as saving a file?

## 6. Three Verified Claims

### Claim 1: `free_hours(day)` is the tool function

Verified by the code:

- `free_hours(day)` is a function.
- It looks up the requested day in the `timetable` dictionary.
- It returns the number of free hours for that day.

The planning loop uses this function to get the available hours.

### Claim 2: The plan uses a maximum of two hours per day

Verified by the code:

```python
use = min(free, remaining, 2)
```

The value `2` is one of the values passed to `min()`. This means the program will never plan more than 2 hours for one day.

### Claim 3: Human approval happens before saving

Verified by the code:

- The program asks for approval before opening `study_plan.txt`.
- The file-opening and writing steps are inside the `if` block for `"yes"`.
- If the answer is not `"yes"`, the program skips the file-writing steps.

This means the plan is saved only after the person approves.

## 7. Sunday Implementation Plan Review

The proposed Sunday plan was reviewed.

The proposed logic was:

1. Add `"Sun"` and its available hours to the timetable.
2. Add `"Sun"` to the list of days checked by the planning loop.
3. Keep the existing goal, 2-hour-per-day limit, verification, and approval logic unchanged.

The proposed logic was considered correct.

The required code lines were:

- The timetable line that adds Sunday.
- The planning-loop line that adds `"Sun"` to the list of days.

The review also identified that Sunday’s available hours need to be confirmed by a human before the value is added.

## 8. Sunday Approval and Execution Status

Sunday’s available hours require **human confirmation**.

The proposed value of 2 was not accepted as confirmed because the human did not provide a valid whole-number approval.

Therefore:

- The Sunday implementation was **not approved**.
- The Sunday implementation was **not executed**.
- `agent_demo.py` was not changed.
- No Sunday timetable entry was added.
- No Sunday planning-loop change was made.

This documentation records the review and the current status only. It does not implement the Sunday change.
