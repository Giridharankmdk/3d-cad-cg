---
name: ai-virtual-teacher-project
description: "New AI Virtual Teacher project — folder, guideline doc, model assignments"
metadata:
  node_type: memory
  type: project
  originSessionId: 7ba52c05-baf0-4cb0-8f95-f2b4d412049a
  modified: 2026-11-16T22:37:49.916Z
---

New project (started 2026-11-17), separate from CAD work: AI teacher "V" that teaches classes
from a real teacher's brief. Parallel agents build PPT + animation video + narration in 2–3 min;
on-screen lip-synced avatar teaches; topic-locked live Q&A (Haiku + RAG over a teacher-approved
pack); hologram deferred to Phase 5.

- Project folder: `C:\Users\Giridharan\Documents\AI-Virtual-Teacher\` (docs/, pipeline/, avatar/, content-agents/)
- Guideline doc (user reviews/edits it): https://claude.ai/artifact/7nWKqyQyyztZvb8S5PBAuL
- User's model split: Fable = architecture/workflow lead; Opus 5.5 (med/high) = hard design + coding; Sonnet 5.5 = execution; Haiku for live Q&A latency.
- Teacher approval gates all content; nothing unreviewed reaches students.
- v1 BUILT (17 Nov 2026) by two Opus subagents + my integration pass: FastAPI backend (app/),
  vanilla JS frontend (static/), SPEC.md is the frozen contract. MOCK_MODE (no API key) serves a
  complete built-in 6th-grade "Free fall" lesson with pre-rendered en-IN-Neerja TTS. run.bat →
  localhost:8000 (teacher.html portal, class.html classroom). Acceptance tests passed: on-topic Q&A
  from pack, cough ignored, 3 mocks → 5-min lockout, R report.
- Decisions: pilot = 6th grade physics free fall, English; 2D avatar first (photo mode via
  localStorage.vteacher_face), R has all controls; echo/acoustics and failure-hardening deferred.
- v2 (17 Nov, user feedback): PPT/slides REMOVED — scene animation synced per-sentence to voice is
  the whole visual; one expressive voice everywhere (emotion→edge-tts prosody); 3D procedural
  Three.js avatar (2D called "very worst") + local webcam motion tracking so V looks at the class;
  mock-mode honesty (non-free-fall topics fail with explanation — "stuck on free fall" was just
  missing API key). SPEC-v2.md is the contract. Fable role-plays principal/teacher/student to
  validate. Claude-Code-prep path: user gives topic in chat, I author lesson JSON into data/lessons/.
- v2 COMPLETE + validated (17 Nov, docs/validation-report.md): 3D Three.js avatar renders well
  (saree, jewellery, lighting; arms need polish), camera.js local motion tracking ("V sees class"
  chip, off by default), per-sentence scene sync, emotion prosody, mock-mode banner, segment-card
  portal review, v1 lessons read-only. Photosynthesis lesson authored by me via chat prep path
  (scratchpad gen script pattern: author JSON + run app.tts.synthesize_script + retime_steps + qa_gate).
  Opus weekly limit hit Nov 17 (resets Nov 21 9:30am IST) — 3D polish agent died mid-pass; Sonnet
  still works for subagents; I finished frontend v2 inline.
- v3 (17 Nov, SPEC-v3.md): photoreal direction ("3D is terrible") — SadTalker installed in
  tools/ (venv + checkpoints, CUDA OK on RTX 4060); app/avatar_video.py renders per-segment
  talking-head mp4s from data/identity/face.png at approve time (paths must be ABSOLUTE —
  subprocess cwd is the SadTalker repo). Live layer = avatarreal.js 2.5D photo rig with portal
  calibration editor. ONE VOICE rule: all stock lines + FAQ answers + simpler/example clips
  pregenerated as Neerja mp3s (app/tools_pregen.py, app/pregen.py); FAQ fast-path answers in
  ~5-15ms server time; acks shortened to <2s; speechSynthesis = offline fallback only.
  Skills: "repeat/simpler/example" intent regex client-side, logged via kind_hint.
  User wants NO manual lesson authoring anymore — portal must self-generate; .env staged, user
  must paste their own sk-ant- key (asked 17 Nov). Sonnet subagents work when Opus is limited.
- Next: real-API run with user's ANTHROPIC_API_KEY, classroom pilot, then local models.
