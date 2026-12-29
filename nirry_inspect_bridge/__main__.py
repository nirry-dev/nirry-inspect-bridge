"""Allow execution via `python -m nirry_inspect_bridge`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
