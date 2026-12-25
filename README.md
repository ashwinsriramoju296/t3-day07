# t3-day07: Shift Handover Brief Generator

Track 3 (AI-First Product), Day 7. Bahrain aviation ground-services scenario.

A small Python service that reads a folder of plain-text shift notes and writes a Markdown handover brief. Rule-based. No API key.

## Run
python -m handover --in samples/ --out brief.md

## Tests
python -m pytest -q
