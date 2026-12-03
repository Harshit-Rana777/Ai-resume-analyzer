"""Module 2 (part): text cleaning and normalisation."""
import re

# Characters kept so that C++, C#, .NET, CI/CD, scikit-learn, node.js survive cleaning.
_ALLOWED = re.compile(r"[^a-z0-9+#./\-\s]")


def clean_text(text: str) -> str:
    """Lowercase, drop unnecessary symbols, collapse whitespace."""
    if not text:
        return ""
    text = text.lower()
    text = _ALLOWED.sub(" ", text)
    # Remove dots/dashes/slashes that are not part of a technical token.
    text = re.sub(r"(?<![a-z0-9])(?!\.net\b)[.\-/]+|[.\-/]+(?![a-z0-9+#])", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
