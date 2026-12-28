"""JSON serialization helpers with strict standards-compliant defaults."""
import json

NAME = "json"
CATEGORY = "data"


def describe():
    return {
        "category": CATEGORY,
        "module": NAME,
        "qualified_name": "data.json",
        "operations": ["dumps", "loads"],
    }


def normalize(value):
    """Validate that value can be represented as standards-compliant JSON."""
    json.dumps(value, ensure_ascii=False, allow_nan=False)
    return value


def validate(value):
    try:
        normalize(value)
        return True
    except (TypeError, ValueError, OverflowError):
        return False


def dumps(value, *, pretty=False, sort_keys=False, ensure_ascii=False):
    """Serialize a Python value; NaN and Infinity are rejected."""
    return json.dumps(
        value,
        ensure_ascii=ensure_ascii,
        allow_nan=False,
        sort_keys=sort_keys,
        indent=2 if pretty else None,
        separators=None if pretty else (",", ":"),
    )


def loads(value, *, reject_duplicate_keys=True):
    """Parse JSON and optionally reject duplicate object keys."""
    def object_pairs(pairs):
        result = {}
        for key, item in pairs:
            if reject_duplicate_keys and key in result:
                raise ValueError(f"duplicate JSON key: {key!r}")
            result[key] = item
        return result

    def reject_constant(constant):
        raise ValueError(f"non-standard JSON constant: {constant}")

    return json.loads(
        value,
        object_pairs_hook=object_pairs,
        parse_constant=reject_constant,
    )


def build(value=None, **options):
    return dumps(value, **options)


__all__ = ["NAME", "CATEGORY", "describe", "normalize", "validate", "dumps", "loads", "build"]
