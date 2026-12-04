# Google Flow with Google Antigravity (agy)

This is the skill file and guard scripts from TechGyro's video "2 AI short films with Google Antigravity + Flow (honest cost test)". With them, Antigravity drives **your own, already-open Google Flow project in Chrome** through the `browser-use` CLI.

Images (Nano Banana) are free. Video clips cost Flow credits, so the skill checks every reference and start frame before each submit and asks you before it spends anything.

## What's in the folder

| File | What it does |
|---|---|
| `FLOW-SKILL.md` | The skill. Antigravity reads it and follows the HARD RULES: reference sheets, a check before every submit, and a credit cap |
| `bu.cmd` | Runs one browser step (`bu.cmd step.py`) with no shell operators on Antigravity's command line, so its safety monitor doesn't ask for approval every time |
| `start-browser.cmd` | Double-click it **once**, from File Explorer, before a session. It connects browser-use to your Chrome so you click "Allow remote debugging?" only once |
| `attach.py` | Used by `start-browser.cmd` |
| `refcheck.py` | The pre-submit check. It prints the mode, the Start/End slots and the attached references, and saves `precheck.png` |
| `attach_ref.py` | Attaches one reference by its exact title. It first switches the picker to "All" (a picker left on "Videos" hides your images) and stops if the attach fails |
| `submit_checked.py` | The only way the agent should click Generate. It refuses unless the expected number of references is attached and the URL isn't an `/edit/` page |
| `download_clip.py` | Downloads one clip from its `/edit/` page through Flow's "Download media" menu (Original size or the free 720p Upscaled) |
| `step.py` | An example of a browser step |

## Install (Windows)
1. Install browser-use: `uv tool install browser-use==1.0.4`. The scripts expect it at `%USERPROFILE%\.local\bin\browser-use.exe`.
2. Unzip `flow-antigravity/` into your Antigravity workspace, for example as `skills/flow-antigravity/`.
3. In Chrome, open `chrome://inspect/#remote-debugging` and turn remote debugging on.
4. Open your Google Flow project in that Chrome.
5. Double-click `start-browser.cmd` and click **Allow** in Chrome once. Keep its window open.
6. In Antigravity: *"Read skills/flow-antigravity/FLOW-SKILL.md and follow it exactly. My Google Flow project is open in Chrome and remote debugging is on. Make the reference sheets first and show me. Ask me before spending any credits."*

Turn remote debugging off when you're done: while it's on, local programs can control that Chrome window.

## What we learned (from the video)
- **On a Google AI Pro *trial*, Antigravity offers only Gemini 4 Hydrogen.** Gemini 4 Carbon, Gemini 4 Neon and the Claude models need paid Google AI Pro. The trial model often skipped checks, which is why these guard scripts exist.
- **Turbo mode didn't stop the "Allow remote debugging?" prompts.** Antigravity stops background processes, and its safety check flags shell operators. `start-browser.cmd` and `bu.cmd` fix that.
- **References can fail to attach without any error.** Run `refcheck.py`, or use `attach_ref.py` and `submit_checked.py`, before every paid clip.
- **Make one clip first,** check it, then the rest. Test at 360p before you pay for 720p.
