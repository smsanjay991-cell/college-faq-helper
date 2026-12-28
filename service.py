MAX_LENGTH = 300


def reply(ok, answer, mode, source=None):
    """Build a standard response dictionary for the web app and future API."""
    return {
        "ok": ok,
        "answer": answer,
        "mode": mode,
        "source": source,
    }


def answer_question(question):
    """Validate the submitted question and return a U1 placeholder reply."""
    if question is None:
        question = ""

    if not question.strip():
        return reply(False, "Please type a question.", "error", None)

    if len(question) > MAX_LENGTH:
        return reply(False, "Please keep it under 300 letters.", "error", None)

    return reply(True, "Question received. Answers come next.", "unknown", None)
