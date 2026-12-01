export const meta = {
  name: 'solidworks-mcp-fix-e2e',
  description: 'Fix verified review findings per file (live retest serialized), then run end-to-end scenarios',
  phases: [
    { title: 'Core fixes', detail: 'swcom.py, app.py, tests/mcp_call.py first (shared by every module)' },
    { title: 'Module fixes', detail: 'one agent per module; static edits parallel, live retests serialized' },
    { title: 'E2E', detail: 'realistic scenarios through MCP + fix defects' },
  ],
}

const ROOT = 'C:\\Users\\giridharan.m\\Documents\\Solidworks- claude integration'
const COMMON = `
You are working on a Python MCP server that lets Claude drive SolidWorks 2018 (API v26, SP1) over COM.
Project root: ${ROOT} (Windows, PowerShell; run Python ONLY via "uv run python ..." from the project root).
READ FIRST: PROGRESS.md, docs/DEV_NOTES.md, solidworks_mcp/swcom.py, solidworks_mcp/app.py, then the file(s) you are assigned.
Conventions: tools are sync functions decorated with @sw_tool(); public units mm/degrees; wrap every SolidWorks object with swcom.typed(obj, "IXxx"); verify signatures against .gen_py/83A33D31-27C5-11CE-BFD4-00400513BB57x0x26x0.py (and swconst in .gen_py/4687F359-...py); ByRef out-params come back in tuples; None for VBA Nothing; raise swcom.SolidWorksError with actionable messages. Match the surrounding code style and comment density. Keep changes minimal and focused.
`
const LIVE_RULES = `
LIVE SolidWorks rules (SolidWorks is running and visible to the user):
- The user has their own unsaved document "Part1" open. NEVER modify, save, close, or run view/display/rebuild operations on it. Before any operation, make sure YOUR document is the active one (activate it explicitly or pass doc=...). Never close documents you did not create.
- Close every document you create before finishing (also on failure). Note: closing an assembly unloads its hidden part docs — re-list documents after each close.
- Save files ONLY under tests/out/<your-label>/.
- Test through the real MCP path: uv run python tests/mcp_call.py --script <steps.json> (or single calls). Look at screenshots (Read the PNGs in tests/out/) when geometry matters.
- If a call hangs > ~2 minutes, a modal dialog probably appeared: report it and avoid that path.
`

const F = args.findings
const norm = f => f.file.replace(/\\/g, '/').replace(/^.*?(solidworks_mcp\/|tests\/)/, '$1')
const byFile = {}
for (const f of F) { const k = norm(f); if (k.endsWith('features.py')) continue; (byFile[k] = byFile[k] || []).push(f) }
const EXTRA = args.extra
for (const k of Object.keys(EXTRA)) { byFile[k] = byFile[k] || []; for (const p of EXTRA[k]) byFile[k].push({ file: k, severity: 'medium', problem: p, fix: '(decide)' }) }

let lockChain = Promise.resolve()
function withLiveLock(fn) { const run = lockChain.then(fn); lockChain = run.catch(() => {}); return run }

const REPORT = {
  type: 'object',
  properties: {
    fixed: { type: 'array', items: { type: 'string' } },
    rejected: { type: 'array', items: { type: 'string' }, description: 'finding + reason it is not real / not worth changing' },
    still_open: { type: 'array', items: { type: 'string' } },
    interface_changes: { type: 'string', description: 'any change to tool names/params/returns or swcom helper behavior other modules or docs must know about' },
  },
  required: ['fixed', 'rejected', 'still_open', 'interface_changes'],
}

function fixPrompt(files, extraNote) {
  return `${COMMON}
${LIVE_RULES}
YOUR TASK: process the review findings for ${files.join(', ')}. For each finding: verify it is real (read code + makepy signatures; reproduce live when behavior is in doubt). Fix real ones; reject false positives with a one-line reason. Findings that describe a MISSING capability (e.g. no way to delete a sketch entity, no STEP import, no face/edge discovery in assemblies) are real gaps: implement them compactly as new tools or parameters in the assigned file if feasible, following existing patterns, and live-test them.
${extraNote || ''}
After fixing, live-retest every tool you touched through tests/mcp_call.py, and run "uv run python tests/mcp_call.py --list" to confirm the server still loads. Report precisely.
Findings:
${JSON.stringify(files.flatMap(f => byFile[f] || []), null, 1)}`
}

phase('Core fixes')
const coreFiles = ['solidworks_mcp/swcom.py', 'solidworks_mcp/app.py', 'tests/mcp_call.py'].filter(f => byFile[f])
const core = await withLiveLock(() => agent(fixPrompt(coreFiles, `These are SHARED files used by every tool module. Every module calls into swcom (app, active_doc, doc_by_name, activate, select). Preserve backward compatibility of helper signatures; if you change behavior (e.g. doc_by_name ambiguity now raising, app() no longer auto-launching), grep all of solidworks_mcp/tools/*.py for call sites and adjust them so nothing breaks, then smoke-test a few tools from different modules live.`),
  { label: 'fix:core', phase: 'Core fixes', schema: REPORT }))
log(`core: fixed ${core ? core.fixed.length : '?'}, rejected ${core ? core.rejected.length : '?'}`)

phase('Module fixes')
const moduleFiles = Object.keys(byFile).filter(f => !coreFiles.includes(f))
const modules = await parallel(moduleFiles.map(file => () => withLiveLock(() => agent(
  fixPrompt([file], `Core changes made just before you (apply/respect them): ${core ? core.interface_changes : '(core fix agent failed; do not rely on core changes)'}. Only edit ${file} (plus a docstring line in app.py INSTRUCTIONS if you add a tool Claude must know about).`),
  { label: `fix:${file.split('/').pop()}`, phase: 'Module fixes', schema: REPORT }).then(r => ({ file, report: r })))))

phase('E2E')
const changes = [core && core.interface_changes, ...modules.filter(Boolean).map(m => m.report && `${m.file}: ${m.report.interface_changes}`)].filter(Boolean).join('\n')
const E2E_SCHEMA = {
  type: 'object',
  properties: {
    scenarios: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, result: { type: 'string', enum: ['pass', 'partial', 'fail'] }, details: { type: 'string' } }, required: ['name', 'result', 'details'] } },
    defects_fixed: { type: 'array', items: { type: 'string' } },
    remaining_limitations: { type: 'array', items: { type: 'string' } },
    tool_count: { type: 'number' },
    artifacts: { type: 'array', items: { type: 'string' }, description: 'paths of key output files (screenshots, step, pdf)' },
  },
  required: ['scenarios', 'defects_fixed', 'remaining_limitations', 'tool_count', 'artifacts'],
}
const e2e = await withLiveLock(() => agent(`${COMMON}
${LIVE_RULES}
Recent interface changes from the fix phase:
${changes}

YOUR TASK: act as Claude using this MCP server for real engineering work. Use ONLY MCP tools via tests/mcp_call.py --script (outputs under tests/out/e2e/). Discover tools with --list and read their descriptions as Claude would. Complete these scenarios; when you hit a defect in a tool module, make a minimal fix and re-run:
1. Mounting bracket: new part; 120x80 mm base plate 10 mm thick; four 8 mm through holes 10 mm from each corner (hole centres 10 mm in from both edges); a 60x10 mm upright wall 50 mm tall on top of the plate along one long edge; 5 mm fillet on the inner wall-to-plate edge (find it with sw_list_faces_edges); material 6061 Alloy; custom properties PartNo=BRK-001 and Description. Verify mass properties: compute the expected volume by hand (plate - holes + wall + fillet material, approximately) and compare; expected mass ≈ volume × 2700 kg/m³. Change a dimension with sw_set_dimension and confirm the volume changes accordingly. Screenshots from isometric and front — Read the PNGs and confirm the geometry looks right. Save tests/out/e2e/bracket.SLDPRT; export bracket.step and bracket.stl.
2. Revolved part: a stepped shaft (e.g. Ø20 x 40 mm + Ø12 x 30 mm) via sw_revolve around a centerline; screenshot; save shaft.SLDPRT.
3. Drawing of the bracket with standard 3 views + isometric (and dimensions if supported), export bracket.pdf; screenshot the sheet.
4. Assembly: insert the bracket and the shaft, mate the shaft into one of the bracket holes or against the wall (e.g. concentric + coincident, or distance), list components and mates, run interference check, screenshot; save assembly.SLDASM.
5. Use sw_api_help + sw_run_python for something without a dedicated tool (e.g. count the bracket body's faces and edges).
Finally run "uv run python tests/mcp_call.py --list" and record the tool count. Close every document you created (not Part1). Report honestly.`,
  { label: 'e2e', phase: 'E2E', schema: E2E_SCHEMA }))

return { core, modules, e2e }
