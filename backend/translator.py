from deep_translator import GoogleTranslator


def translate_to_english(text: str) -> str | None:
    cleaned = (text or "").strip()
    if not cleaned:
        return None

    try:
        translated = GoogleTranslator(
            source="auto",
            target="en"
        ).translate(cleaned)

        if not translated:
            return None

        # Clean output
        translated = translated.strip().split("\n")[0]

        # Remove trailing punctuation
        translated = translated.rstrip(".,;:!?")

        return translated

    except Exception:
        return None