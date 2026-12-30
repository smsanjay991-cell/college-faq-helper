from pathlib import Path
import re

FAQ_FILE = Path(__file__).resolve().parent / "data" / "faq.md"

SKIP = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "by",
    "can",
    "college",
    "do",
    "does",
    "for",
    "from",
    "get",
    "have",
    "how",
    "i",
    "in",
    "is",
    "it",
    "me",
    "my",
    "need",
    "of",
    "on",
    "or",
    "please",
    "tell",
    "the",
    "this",
    "to",
    "what",
    "when",
    "where",
    "which",
    "who",
    "will",
    "with",
    "you",
    "your",
}


def words(text):
    """Extract lowercase, normalized, non-stopword terms from text."""
    if not text:
        return set()

    useful = set()
    for raw_word in re.findall(r"[a-z0-9]+", text.lower()):
        if raw_word in SKIP:
            continue
        if len(raw_word) > 3 and raw_word.endswith("s") and not raw_word.endswith("ss"):
            word = raw_word[:-1]
        else:
            word = raw_word
        if word not in SKIP:
            useful.add(word)
    return useful


def load_sections(path=FAQ_FILE):
    """Read UTF-8 Markdown FAQ file and split it into heading/text sections."""
    sections = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            sections.append({"title": line[3:].strip(), "text": ""})
        elif sections and line.strip():
            old_text = sections[-1]["text"]
            sections[-1]["text"] = (old_text + " " + line.strip()).strip()
    return sections


def search(question, sections, minimum=2):
    """Return the highest-scoring FAQ section (or None if below minimum)."""
    question_words = words(question)
    if not question_words:
        return None

    best_section = None
    best_score = 0

    for section in sections:
        title_words = words(section["title"])
        text_words = words(section["text"])
        score = (len(question_words & title_words) * 2) + len(question_words & text_words)
        if score > best_score:
            best_score = score
            best_section = section

    if best_score < minimum:
        return None
    return best_section
