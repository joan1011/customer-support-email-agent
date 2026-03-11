"""Shared utility helpers."""

import re


def strip_html(text: str) -> str:
    """Remove HTML tags, inline styles, and scripts; normalise whitespace."""
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def truncate(text: str, max_chars: int = 2000) -> str:
    """Truncate text to a maximum character count."""
    return text[:max_chars] if len(text) > max_chars else text
