"""Choose the safe YAML reader and its parse errors once per process."""

import yaml


def _select_reader() -> tuple[type, tuple[type[Exception], ...]]:
    fallback = yaml.SafeLoader, (yaml.YAMLError,)
    loader = getattr(yaml, "CSafeLoader", None)
    if loader is None:
        return fallback

    # Some libyaml builds produce a null tag even on a valid mapping.
    try:
        if yaml.load("id: sample\nitems: [a, b]", Loader=loader) != {
            "id": "sample",
            "items": ["a", "b"],
        }:
            return fallback
    except Exception:
        return fallback

    # The extension can have a second copy of PyYAML's exception hierarchy.
    # Discover its actual base here, never catch arbitrary errors on records.
    try:
        yaml.load("id: [unclosed", Loader=loader)
    except yaml.YAMLError:
        return loader, (yaml.YAMLError,)
    except Exception as error:
        for base in type(error).__mro__:
            if base.__name__ == "YAMLError":
                return loader, (yaml.YAMLError, base)
    return fallback


YAML_LOADER, YAML_ERRORS = _select_reader()
