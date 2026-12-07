# G31 SleepGuardian · Final submission (MyCourseVille)

Due **Tue 8 Dec 2026 23:59** (no penalty until Wed 9 Dec 06:00). Brief §4.5.

| # | Item | File / link | Status |
|---|------|-------------|--------|
| 1 | Presentation slides | `docs/submission/G31_SleepGuardian_Slides.pdf` (12 pages) | ready |
| 2 | Final report (PDF, ≤10 pages) | `docs/submission/G31_SleepGuardian_Final_Report.pdf` (8 pages) | ready |
| 3 | Video 3–5 min, uploaded (unlisted OK) + link | `docs/submission/video/G31_SleepGuardian_Demo.mp4` (3:59, 1080p, -16 LUFS, original background music ducked under the VO, no burned-in captions) + `.th.srt` / `.en.srt` | upload to YouTube, paste link |
| 4 | Source code archive + Git link | `G31_SleepGuardian_Source.zip` (git archive of `main`, without STEP/STL, checkpoint media and MP4s) + https://github.com/fifaak/embed_finalproj | **repo must be public** |
| 5 | Peer evaluation | MyCourseVille form | each member, individually |

## Before pressing submit
- [ ] Repo visibility is **Public** (the report says it is; graders must be able to open it). Settings → General → Danger Zone → Change visibility.
- [ ] M8: every member has at least one commit on `main` (check `git log --format='%an' | sort -u`).
- [ ] YouTube: upload the MP4 as Unlisted, add `G31_SleepGuardian_Demo.th.srt` (Thai) and `.en.srt` (English) under Subtitles, copy the link.
- [ ] No secrets in the repo: only `secrets.h.example` and `.env.example` are committed.

## Rebuild the video
`docs/submission/video/tools/master_vo.sh <unzipped VO dir> /tmp/vo_studio` first (studio VO chain), then:
`python3 docs/submission/video/tools/assemble_video.py --vo <VO zip or folder> --tight --no-burn --music docs/checkpoint/SleepGuardian_bgm_original.mp3` (footage in `docs/submission/video/footage/`: S02, S04–S08 and S21 are 3D-model camera moves, see `tools/demo3d/model3d/`; slides get Ken Burns pans from `KB` in the assembler).
