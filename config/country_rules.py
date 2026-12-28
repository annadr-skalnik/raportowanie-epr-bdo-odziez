from __future__ import annotations

SPECIAL_SOURCE_TO_COUNTRY = {
    "inpost buy": ".pl",
    "mediaexpert": ".pl",
}

KNOWN_SUFFIXES = {
    ".bg", ".cz", ".de", ".fr", ".hu", ".it", ".pl", ".ro", ".sk"
}


def map_source_to_country(source: str | None) -> str:
    if not source:
        return "inne"
    cleaned = str(source).strip().lower()
    if cleaned in SPECIAL_SOURCE_TO_COUNTRY:
        return SPECIAL_SOURCE_TO_COUNTRY[cleaned]
    if "." in cleaned:
        suffix = "." + cleaned.split(".")[-1]
        if suffix in KNOWN_SUFFIXES:
            return suffix
        return suffix
    return cleaned
