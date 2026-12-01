# Global defaults (all projects)

## Video content creation and video editing -> Manim-Video-guideskill (FIXED default since 2026-11-26)
For ANY request to create an educational/explainer/lecture/chapter video, a 3Blue1Brown-style animation, or to
edit, re-time, re-voice, re-render, subtitle or QA such a video, read ONLY this folder first and follow it:
`C:\Users\Giridharan\Documents\realtime-narrator\Manim-Video-guideskill\README.md`
(skills: `skills/chapter-transcript`, `skills/chapter-elaborate`, `skills/session-video`, `skills/vision-qa`;
agent prompts `agents/`; error log `knowledge/ERROR_LOG.md`; history `reference/EXPERIMENTS.md`).
- Method frozen = Exp naration 7: transcript -> very detailed elaborated script (Claude Sonnet, coverage lint) ->
  Naration Manim sessions (Sonnet writes Manim code, Claude Opus 5.5 repairs + vision QA, never skipped).
- Chapter = main topics > subtopics; every subtopic taught 5-10 min with clear worked examples; every textbook
  point covered, nothing reduced; sessions >= 30 min, >= 3 per chapter.
- Voice frozen: Kokoro-82M `am_michael`, speed 0.95. Output 1080p60 mp4 + soft subtitles + chapters + .srt + index.
- Index very detailed: every ~30 s = one clip (start/end, summary, 15-20 tags) under main topic > subtopic
  (`skills/clip-index`, `clip_index.json/.md`), so any part can be found and cut as a clip.
- A new problem = fix the class of error in code or a lesson + an ERROR_LOG row; never hand-patch one video.
- Everything else is a read-only reference: `realtime-narrator/experiments/*` (frozen) and the older pipelines below.

## Older video pipeline (read-only reference since 2026-11-26): EXPERIMENT_MANIM
Kept for reference only (do not use for new videos unless the user names it explicitly): the pipeline in
`C:\Users\Giridharan\Documents\EXPERIMENT_MANIM` and its skills:
- `lecture-video` - make a lecture video from a PDF/chapter/topic (full pipeline, resumable).
- `lecture-director` - write or revise one scene's script (narration + visuals + cues) in the Scene Script DSL.
- `video-edit` - change an existing lecture: one scene, the narration, the tempo, subtitles, cuts/joins.
- Agents: `scene-director` (writes/repairs one scene script), `scene-inspector` (frame-by-frame review).

House rules for every video:
1. Sonnet writes detailed scene scripts; the deterministic `edu_kit` runtime builds the video. Never hand-write
   Manim code per scene and never add an LLM call where a deterministic check can do the job.
2. Voice: Kokoro-82M `am_michael` (never change the voice). Default tempo 0.8 = the user's chosen pace
   (`TEMPO` in `src/config.py`; TTS speed = 0.95 x TEMPO = 0.76; animations/pauses scale with it natively).
3. Overlaps, cue sync, annotation density and leftovers are guaranteed in code (`edu_kit`, `script_lint.py`,
   dry-run audit). When a video shows a new problem, fix the class of error there and log it in
   `knowledge/ERROR_LOG.md`, then re-render - do not patch the single video by hand.
4. Output = 1080p60 mp4 with soft subtitles + chapters, plus a sidecar .srt.
5. The older pipelines (`physics-3b1b-local-studio`, `claude-teacher`, `with 3d teacher`) are read-only references.
