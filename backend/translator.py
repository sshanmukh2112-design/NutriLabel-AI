from __future__ import annotations

import html
import os


_CLIENT = None
_PARENT = None
_CLIENT_INIT_ATTEMPTED = False
translation_cache: dict[str, str] = {}

# Layer 1: Local alias dictionary for common multilingual ingredient terms.
LOCAL_ALIASES = {
    # Hindi
    "दूध": "milk",
    "दही": "curd",
    "चावल": "rice",
    "गेहूं": "wheat",
    "आटा": "atta",
    "मैदा": "maida",
    "घी": "ghee",
    "तेल": "oil",
    "चीनी": "sugar",
    # Telugu
    "పాలు": "milk",
    "పెరుగు": "curd",
    "బియ్యం": "rice",
    "గోధుమ": "wheat",
    "పిండి": "flour",
    "నెయ్యి": "ghee",
    "నూనె": "oil",
    "చక్కెర": "sugar",
}


def _resolve_project_id() -> str | None:
    return os.getenv("GOOGLE_CLOUD_PROJECT") or os.getenv("GCLOUD_PROJECT")


def _get_client_and_parent():
    global _CLIENT, _PARENT, _CLIENT_INIT_ATTEMPTED

    if _CLIENT_INIT_ATTEMPTED:
        return _CLIENT, _PARENT

    _CLIENT_INIT_ATTEMPTED = True

    try:
        from google.cloud import translate
        import google.auth

        project_id = _resolve_project_id()
        if not project_id:
            _, project_id = google.auth.default()

        if not project_id:
            return None, None

        _CLIENT = translate.TranslationServiceClient()
        _PARENT = f"projects/{project_id}/locations/global"
        return _CLIENT, _PARENT

    except Exception:
        _CLIENT = None
        _PARENT = None
        return None, None


def _clean_translated_text(text: str | None) -> str | None:
    cleaned = html.unescape((text or "").strip())
    if not cleaned:
        return None

    cleaned = cleaned.splitlines()[0].strip().strip('"').strip("'").lower()
    return cleaned or None


def translate_text(text: str) -> str | None:
    cleaned = (text or "").strip()
    if not cleaned:
        return None

    # Flow:
    # input -> cache -> local alias -> google translate -> cache -> return/None
    cache_key = cleaned
    if cache_key in translation_cache:
        return translation_cache[cache_key]

    alias_value = LOCAL_ALIASES.get(cleaned) or LOCAL_ALIASES.get(cleaned.lower())
    if alias_value:
        normalized_alias = _clean_translated_text(alias_value)
        if normalized_alias:
            translation_cache[cache_key] = normalized_alias
            return normalized_alias

    client, parent = _get_client_and_parent()
    if not client or not parent:
        return None

    try:
        response = client.translate_text(
            request={
                "parent": parent,
                "contents": [cleaned],
                "mime_type": "text/plain",
                "target_language_code": "en",
            }
        )

        if not response.translations:
            return None

        translated = response.translations[0].translated_text
        normalized_translation = _clean_translated_text(translated)
        if not normalized_translation:
            return None

        translation_cache[cache_key] = normalized_translation
        return normalized_translation

    except Exception:
        return None


# Backward-compatible alias used by matcher.py
def translate_to_english(text: str) -> str | None:
    return translate_text(text)
