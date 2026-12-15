"""Command-line entry point for BinerEx."""
from __future__ import annotations
import argparse, json, platform
from . import __version__, module_registry, text
def main(argv=None):
    parser=argparse.ArgumentParser(prog="binerex",description="BinerEx modular Python development framework")
    parser.add_argument("--version",action="version",version=f"%(prog)s {__version__}")
    commands=parser.add_subparsers(dest="command")
    commands.add_parser("info",help="show runtime and module information")
    commands.add_parser("modules",help="list all feature modules")
    commands.add_parser("check",help="import and verify the full module catalogue")
    slug=commands.add_parser("slugify",help="convert text into a URL-friendly slug")
    slug.add_argument("value")
    args=parser.parse_args(argv)
    if args.command=="info":
        print(json.dumps({"name":"BinerEx","version":__version__,"python":platform.python_version(),"platform":platform.platform(),"modules":len(module_registry.MODULES)},indent=2))
    elif args.command=="modules": print("\n".join(module_registry.list_modules()))
    elif args.command=="check": print(json.dumps(module_registry.verify_modules(),indent=2))
    elif args.command=="slugify": print(text.slugify(args.value))
    else: parser.print_help()
    return 0
if __name__=="__main__": raise SystemExit(main())
