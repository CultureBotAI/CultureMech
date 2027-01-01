"""Normalize imported component and solution names before indexing them."""

# Discretionary hyphens and zero-width formatting characters (#406, #619).
INVISIBLE_CHARACTERS = "\u00ad\u200b\u200c\u200d\u2060\ufeff"
_INVISIBLE = str.maketrans("", "", INVISIBLE_CHARACTERS)


def clean_component_name(name: str | None) -> str:
    """A source component name with invisible characters removed.

    NBSP (U+00A0) is deliberately NOT in the strip set: it is a visible space
    and removing it would join two words. It is normalised to a plain space
    instead, so the name still matches on whitespace.
    """
    if not name:
        return ""
    return str(name).translate(_INVISIBLE).replace("\u00a0", " ").strip()
