"""Command-line entry point for BinerEx."""
from __future__ import annotations
import argparse
import json
import platform
from . import __version__
from . import text

def main() -> int:
    parser = argparse.ArgumentParser(prog="binerex", description="BinerEx utility toolkit")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("info", help="show BinerEx and Python runtime information")
    slug = subparsers.add_parser("slugify", help="convert text into a URL-friendly slug")
    slug.add_argument("value")
    args = parser.parse_args()
    if args.command == "info":
        print(json.dumps({"name": "BinerEx", "version": __version__,
                          "python": platform.python_version(), "platform": platform.platform()}, indent=2))
    elif args.command == "slugify":
        print(text.slugify(args.value))
    else:
        parser.print_help()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
