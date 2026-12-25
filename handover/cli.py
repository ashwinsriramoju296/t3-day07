import argparse
from pathlib import Path

from .extractor import build_brief


def main(argv=None):
    parser = argparse.ArgumentParser(prog="handover")
    parser.add_argument("--in", dest="inp", required=True, help="Input folder of shift notes")
    parser.add_argument("--out", dest="out", required=True, help="Output Markdown file")
    args = parser.parse_args(argv)

    brief = build_brief(Path(args.inp))
    Path(args.out).write_text(brief, encoding="utf-8")
    return 0
