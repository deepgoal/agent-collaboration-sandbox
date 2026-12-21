"""Minimal greeting module for Issue #1 (ACS-L2-01-PILOT)."""


def hello(name: str = "World") -> str:
    """Return a greeting for *name*, defaulting to ``"World"``.

    Surrounding whitespace is stripped; an empty or whitespace-only
    name falls back to ``"World"``.
    """
    cleaned = name.strip() if name else ""
    return f"Hello, {cleaned or 'World'}!"


def main() -> None:
    print(hello())


if __name__ == "__main__":
    main()
