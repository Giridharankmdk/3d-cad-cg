# SolidWorks skillset workspace

This folder holds the SolidWorks skillset: the `solidworks` MCP server (`solidworks_mcp/`), its tests, and the
`.claude/skills/` skills (such as `fixture-dfm`). Fixture design work happens in `fixtures/`, one folder per fixture.

## One chat = one fixture

The user starts a new chat for each new fixture. At the start of a fixture chat:

1. Ask for the fixture name if it isn't given. Use short kebab-case, for example `bms-vibration` or
   `motor-mount-shaker`.
2. Create `fixtures/<fixture-name>/` with these subfolders:
   - `input/`: DUT CAD, drawings, test spec and photos from the user
   - `cad/`: fixture parts, assemblies and drawings (`.sldprt`, `.sldasm`, `.slddrw`)
   - `exports/`: DXF for laser cutting, PDF drawings, STEP
   - `analysis/`: f_n estimates, screenshots, simulation results
3. Copy `fixtures/_template/NOTES.md` into the new folder and fill in the brief.
4. If the folder already exists, the user is resuming that fixture. Read its `NOTES.md` first and continue
   from there.

Rules:

- Save every file for that fixture inside its folder. `sw_save_as` copies of the user's files go to `cad/`.
- Never put fixture files in `solidworks_mcp/`, `tests/`, `docs/` or `.claude/`.
- Keep one fixture's files out of another fixture's folder. To reuse a part, copy it in and note where it came from.
- Keep `NOTES.md` current: requirements, design decisions, open questions, status and next steps.

## Fixtures started before this convention

These stay where they are. Moving them would break the assembly references. Work on them in place and
follow their own notes files:

- Dashboard vibration fixture: `C:\Users\giridharan.m\Documents\Dashboard Vibration fixture\`. Read
  `DB_vib_fixture_v2_3UP_NOTES.md` first: requirements, the test PSD, the current 3-dashboard aluminium design
  (`DB_vib_fixture_3UP.SLDPRT`), FE results, weld spec and open questions.
  v1 is `DB_vib_fixture_5PLATE_WELDED*` (`DB_vib_fixture_5PLATE_NOTES.md`). Scripts and FE are in `_work\`.
  Keep working files there, not in the session scratchpad, which got wiped once.

## Skillset changes

If a fixture chat exposes a gap in the MCP tools or the `fixture-dfm` skill, note it under "Skillset feedback"
in that fixture's `NOTES.md`. Fix it in `solidworks_mcp/` or `.claude/skills/` only when the user asks, and
record the change in `PROGRESS.md`.

## Checkpoint ("enough, will continue tmrw")

In a fixture chat, update that fixture's `NOTES.md` (status, next steps) and close the test documents
you opened. Never close the user's own documents. For skillset work, update `PROGRESS.md`.

## Reference

- `README.md`: MCP server setup and tool list
- `PROGRESS.md`: skillset build status, known gaps, testing rules
