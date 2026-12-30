from ai import ask_model
from faq import load_sections, search

MAX_LENGTH = 300
UNKNOWN_ANSWER = "I do not know. Please contact the college office."


def reply(ok, answer, mode, source=None):
    """Build a standard response dictionary for the web app and future API."""
    return {
        "ok": ok,
        "answer": answer,
        "mode": mode,
        "source": source,
    }


def answer_question(question):
    """Validate the submitted question, search the FAQ, and generate a grounded reply."""
    if question is None:
        question = ""

    if not question.strip():
        return reply(False, "Please type a question.", "error", None)

    if len(question) > MAX_LENGTH:
        return reply(False, "Please keep it under 300 letters.", "error", None)

    sections = load_sections()
    match = search(question, sections)
    if match is None:
        return reply(True, UNKNOWN_ANSWER, "unknown", None)

    ai_answer = ask_model(question, match)
    if ai_answer is None:
        return reply(True, match["text"], "faq_fallback", match["title"])
    if ai_answer == "UNKNOWN":
        return reply(True, UNKNOWN_ANSWER, "unknown", None)

    return reply(True, ai_answer, "ai", match["title"])
