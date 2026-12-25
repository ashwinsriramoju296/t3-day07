# PRD: Shift Handover Brief Generator

## Product name
Shift Handover Brief Generator (handover)

## Who uses it
Duty supervisors and ground-operations managers at an aviation ground-services operator. They run shifts at a single station and hand over to the next shift. The buyer is the operations director. The daily user is the duty supervisor at end of shift.

## The one job
Turn a folder of plain-text shift notes into one Markdown handover brief that lists what changed, grouped by category, with a link back to the source note for each item. Nothing else.

## Workflow before
1. Supervisor finishes shift.
2. Supervisor writes free-text notes in a text file or email.
3. Next supervisor reads all notes from the last shift, plus any earlier ones.
4. Next supervisor asks colleagues what changed.
5. Handover brief is written by hand or skipped.
6. Changes get missed. Open items stall.

## Workflow after
1. Supervisor finishes shift and drops the note file into the input folder.
2. Run: python -m handover --in samples/ --out brief.md
3. The brief is ready in seconds.
4. Next supervisor reads one Markdown file.
5. Each item shows its source note, so details can be checked.

## Data it reads
- Plain-text files in one input folder (.txt, .md, or any file).
- Expected content: section headers such as Equipment, Flights, Incidents, Staffing, Weather, Open items, Notes.
- Bullet lines under each section.
- No database. No API. No personal data beyond what the operator writes.

## Refusal cases
1. Empty input folder: the tool writes a brief that says "No shift notes found" and lists zero items. It does not invent content.
2. Notes with no extractable changes: the tool writes "No changes recorded in the provided notes."
3. A note that asks the tool to generate a flight schedule, roster, or forecast: the tool ignores the request. It only summarizes the provided notes.
4. A request to include data not in the notes: the tool refuses. It never fabricates names, numbers, or events.
5. A request to send or publish the brief: the tool does not send anything. It only writes a local Markdown file.

## Acceptance tests
Each test is proved by the command shown.

1. CLI runs successfully on the sample folder and creates the output file.
   Command: python -m handover --in samples/ --out brief.md
   Expected: exit code 0 and brief.md exists.

2. The brief contains at least 3 handover items.
   Command: python -m handover --in samples/ --out brief.md && grep -c "^- " brief.md
   Expected: a number of 3 or higher.

3. A known change from a sample note appears in the brief (traceability).
   Command: python -m handover --in samples/ --out brief.md && grep -q "GPU-7" brief.md
   Expected: exit code 0.

4. An empty input folder produces a refusal brief with zero items.
   Command: mkdir -p /tmp/empty && python -m handover --in /tmp/empty --out brief.md
   Expected: brief.md contains "No shift notes found" and has zero lines starting with "- ".

5. Output is deterministic: two runs on the same input produce identical bytes.
   Command: python -m handover --in samples/ --out a.md && python -m handover --in samples/ --out b.md && cmp a.md b.md
   Expected: cmp prints nothing and exits 0.

## Out of scope
- No web UI.
- No API key or model.
- No database.
- No sending or publishing.
- No real people or real company names in samples.
