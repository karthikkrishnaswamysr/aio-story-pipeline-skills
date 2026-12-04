---
name: flow-antigravity
description: Drive Google Flow (flow.google.com: Nano Banana images, Omni/Veo video, Frames image-to-video) inside the user's own already-running Chrome via the browser-use CLI over CDP, then download and clean the results. Use whenever a task needs Flow stills or clips, "use Flow", "generate in Flow", a Flow project URL, or checking Flow credits. Never launches a new browser.
---

# Google Flow via browser-use (the user's real Chrome)

The user wants Flow driven in **their own open Chrome** (signed in, their project tabs), never a fresh/headless browser.
Images are free; video costs credits, so every submit is verified by screenshot first.

## HARD RULES (read first; skipping these has already wasted credits)
**1. Check references before every submit.** Flow sometimes fails to attach a reference or start frame without any
error, and the take then spends credits on the wrong character.
1. After adding references and typing the prompt, and **before** clicking submit, run:
   `bu.cmd refcheck.py` (run from this skill's folder, or give the full path to both files)
2. It prints the mode chip, the Start/End slots with their image counts, `ref_images` (images attached in the prompt
   bar) and the prompt. It also saves `precheck.png`. **Open that screenshot and look at it.**
3. Submit only if ALL of these are true:
   - the chip shows the right mode, resolution and length;
   - every reference you meant to add is visible as a thumbnail, and it is the right image (not just any image);
   - in Frames mode, the Start slot shows `images:1` and its thumbnail is the right still;
   - the prompt text is complete;
   - the URL has no `/edit/`.
4. If anything is missing: re-add it, then run refcheck again. If the reference still fails after 2 tries, STOP and
   tell the user. Never submit with a reference missing, "to see what happens".

**2. Make a reference sheet for every recurring character, and attach it to every shot.**
1. Before any shot with a recurring character, make that character's **reference sheet** as a Nano Banana still
   (0 credits). One image, plain light-grey background, no text:
   - front, three-quarter, side and back views;
   - 3 head close-ups with expressions (neutral, happy, worried);
   - the same outfit, colours and props in every view.
   - Prompt: "Character reference sheet of <full description>, front, three-quarter, side and back views plus three
     facial-expression close-ups, same outfit in every view, plain light grey background, even studio light, no text,
     no labels. <style line>".
2. Rename the result in Flow to `REF_<name>` (for example `REF_KING`) so the picker search finds it. Download a copy to
   the project's `refs/` folder.
3. Show the sheet to the user before using it.
4. Do the same for each recurring prop or location if it must stay the same (`REF_<thing>`).
5. **Every** still or clip containing that character attaches its `REF_` sheet (refcheck must show it). The prompt
   says "the same character as in the reference sheet (<name>), same face, outfit and colours".
6. Clips: get the look right in a **free still first** (with the sheet attached). Then animate that still as the
   start frame. Never discover a wrong character in a paid clip.

**3. Spending.**
- Quote the user the total credits before starting, and stop at the cap they approve.
- Test new looks at 360p. Use 720p only for approved takes.
- After 1 failed paid take, stop and diagnose (refcheck, prompt). After 2 failed paid takes in a row, stop and ask the
  user.
- Keep a ledger in the project folder, `credits.md`, with a line per take: time, mode, resolution, credits, result
  (keep/fail + why).

## 0. Setup (once per machine; check before redoing)
- CLI: `browser-use` 1.0.4 installed with `uv tool install browser-use==1.0.4`; binary at `~/.local/bin/browser-use`.
  On Windows, `bu.cmd` and `start-browser.cmd` call it by its full path (`%USERPROFILE%\.local\bin\browser-use.exe`),
  so no PATH change is needed.
- Chrome remote debugging: the user enables it at `chrome://inspect/#remote-debugging` → "Server running at
  127.0.0.1:9222". If attach fails, ask them to enable it there (don't relaunch Chrome with flags).
- After enabling, run `browser-use --reload` once so the daemon re-attaches to that Chrome. `browser-use --doctor` diagnoses.

## 1. Calling pattern (no permission prompts)
Write each browser step as a small Python file with the file tool, for example `step.py`. The browser-use helpers are
pre-imported. Then run it with ONE plain command:
```
bu.cmd step.py
```
`step.py` contains, for example:
```python
for t in list_tabs(): print(t.get('title','')[:50], '|', t.get('url','')[:90], '|', t.get('targetId'))
```
**Command rules.** Antigravity's safety monitor asks the user to approve, even in Turbo, whenever a command breaks
one of these:
- Never put shell operators in a command: no `|`, `;`, `&&`, `>`, `<`, heredocs, or `export`.
- Never set BypassSandbox.
- If bu.cmd reports that Chrome is asking "Allow remote debugging?", do NOT retry. Stop and ask the user to
  double-click `start-browser.cmd` (in this skill's folder) from File Explorer and click Allow once, then continue.
  Antigravity kills any background process its commands start, so the browser-use connector must be started
  outside Antigravity.
- Never run `browser-use --reload` unless an attach actually failed. Each reconnect makes Chrome ask "Allow remote
  debugging?" again.
- Keep each step short, and end it with `capture_screenshot(...)`.
Helpers used: `list_tabs()`, `switch_tab(targetId)`, `new_tab(url)`, `close_tab(id)`, `goto_url(url)`, `page_info()`
(has `url`), `click_at_xy(x,y)`, `type_text(s)`, `press_key('Escape')`, `wait(sec)`, `js(expr)` (returns a string; wrap
in an IIFE and `JSON.stringify`), `cdp(method, **params)`, `capture_screenshot(path, max_dim=1200)`.
Then **Read the screenshot PNG** to see the page. Tab IDs change between sessions: always `list_tabs()` first, and
`switch_tab` to the existing Flow project tab rather than opening a new one.

## 2. Find controls instead of trusting old coordinates
Coordinates depend on the user's window size. Locate prompt-bar buttons each session:
```python
print(js("(()=>{const o=[];document.querySelectorAll('button,[role=button],textarea,[contenteditable=true]').forEach(e=>{const b=e.getBoundingClientRect();if(b.width&&b.y>700)o.push([e.tagName,(e.innerText||e.getAttribute('aria-label')||e.placeholder||'').slice(0,40).split(String.fromCharCode(10)).join(' '),Math.round(b.x+b.width/2),Math.round(b.y+b.height/2)])});return JSON.stringify(o)})()"))
```
The bottom bar has: add-reference (+), prompt box, settings chip (mode/model/aspect/resolution), submit arrow.
Settings chip opens a menu: Image / Video tabs; for video, **Frames** (start/end frame), aspect 16:9, 360p/720p.
Read the live cost before any video submit:
```python
print(js("(()=>{const t=document.body.innerText;const i=t.indexOf('Generating will use');return i<0?'(menu closed)':t.slice(i,i+34)})()"))
```

## 3. Generate stills (Nano Banana, 0 credits)
1. Settings → Image. `press_key('Escape')`.
2. Click the prompt box; confirm focus is the prompt and not something else:
   `js("document.activeElement && (document.activeElement.tagName+' '+(document.activeElement.getAttribute('placeholder')||document.activeElement.getAttribute('aria-label')||''))")`
3. `type_text(prompt)`, screenshot, check, then click submit. Images take ~45–70 s.
4. Character consistency: + (add reference) → search box at the top of the picker → type part of the asset name → select →
   **check the preview in a screenshot** (list reorders by recent use) → "Add to prompt" → then type the prompt
   ("...the exact same man from the reference image...").
Prompt habits: lead with a shared LOOK string ("Cinematic 35mm film still, photorealistic, ... 16:9. No text, no logos,
no watermark."), avoid real brands, one prompt per submit.

## 4. Generate clips (Omni Flash; credits)
Costs seen Nov 2026: 6 s clip = **6 credits at 360p, 18 at 720p**. Confirmed 2026-11-23:
Omni **video restyle** (uploaded clip + refs) 360p = **6**, a **start-frame** take = **5**, Nano Banana stills = 0, Flow's
**Upscaled 720p** download of a 360p keeper = **0** (but it returns 143 frames for a 144-frame clip: restore the last
frame from the 360p original). The account gets **+50 credits daily**: log debits per take, not balance differences.
**Video models and live costs read 2026-11-25** (settings chip → Video; read 'Generating will use'): modes **Frames** (start/end frame) and **Ingredients** (reference images). Omni 1.2 Flash 6 s: 360p **6**, 720p **18** (same in both modes). Veo 3.1 8 s at 720p: **Lite 10**, Fast 20, Quality 100. Omni 1.1 Flash, Veo Fast and Veo Quality show 'Leaving 5 Dec'. Veo 3.1 Lite 720p is the cheapest 720p option (and longer: 8 s).
Quote the user the total before spending, and **stop at the approved cap** (don't set your own higher limit).
1. Settings → Video → Frames, 16:9, resolution → read "Generating will use N credits" → Escape.
2. Start-frame slot → picker → search → select → screenshot preview → add.
3. Click prompt box, type a motion-only prompt ("Very slow push-in... No cuts, no text."), screenshot, verify the bar
   shows Video / Frames / right resolution / the right start frame, then submit. Clips take a few minutes.

## Upload an image (works on /u/2/, 2026-11-25)
Frames → Start (or + picker) → "Upload media" opens a native file dialog that CDP can't see. Patch the click first, then
set the file and fire change:
```python
js("""(()=>{const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'){window.__fiEl=this;this.setAttribute('data-fi','1');if(!this.isConnected)document.body.appendChild(this);return;}return o.call(this)};return 1})()""")
# click "Upload media", then:
upload_file('[data-fi]', r'C:\path\to\image.jpg'); js("(()=>{window.__fiEl.dispatchEvent(new Event('change',{bubbles:true}));return 1})()")
```
The file appears under Uploads (and at the top of Images) after ~10 s; click it to set the Start frame.
Veo clips carry a small "Veo" text mark bottom-right (1280x720: `delogo=x=1210:y=682:w=66:h=34`); inpaint it from a
last frame before chaining (cv2.inpaint on the bright pixels). Nano Banana stills: the sparkle; `sparkle_unblend` only
half-fits a still, cv2 inpaint of a median-diff mask works.

Frames-mode lesson (2026-11-25): if the end frame's composition or style differs from the start,
Veo cross-dissolves to it mid-clip instead of moving the camera there. Use start-frame only for camera moves, or an end
frame re-framed from the same still. A Nano Banana sparkle left on a start frame gets baked into the clip.

## 5. Traps that already cost credits
- **Clicking any grid tile opens that asset's editor** (URL contains `/edit/`). Its prompt box is a *video-edit* box that
  spends credits on the user's existing clip. Before submitting, check `page_info()['url']` has no `/edit/`.
- The prompt box grows upward while typing, so a click at a pre-typing coordinate can land on a grid tile.
- Leave an editor with `goto_url(project_url)`, never by clicking around.
- After a misfire, check spend at `https://one.google.com/ai/activity?utm_source=flow` (read `document.body.innerText`
  around "Google Flow credits") and tell the user.

## 6. Download
- **Stills**: fetch in-page as data URLs from the project grid (tiles have alt starting "Tile displaying a user's image"):
```python
import json, base64, os
r = js("""(async()=>{const res=[];for(const im of [...document.querySelectorAll('img')].filter(i=>(i.alt||'').startsWith("Tile displaying a user's image"))){let el=im,cap='';for(let k=0;k<6&&el;k++){el=el.parentElement;if(el&&el.innerText&&el.innerText.trim()){cap=el.innerText.trim();break}}
 const b=await (await fetch(im.currentSrc||im.src)).blob();const d=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(b)});res.push([cap.slice(0,60),d]);}return JSON.stringify(res)})()""")
for cap, d in json.loads(r):
    open(os.path.join(OUT, ''.join(c if c.isalnum() else '_' for c in cap)[:45] + '.jpg'), 'wb').write(base64.b64decode(d.split(',',1)[1]))
```
- **Videos**: in-page fetch/urllib fails (cookies/CORS). Use `download_clip.py`: copy it, set `EDIT_URL` and
  `QUALITY`, run it with `bu.cmd`. Selectors checked 3 Dec 2026:
  - The download button is `button[aria-label="Download media"]`; its icon text is "download". It sits top-right of
    the `/edit/` view, next to Share and Move to trash.
  - The menu items are `[role=menuitem]`: "270p Animated GIF", "360p Original size", "720p Upscaled". Match by
    text with `indexOf('Original size')`.
  - Files land in your Chrome download folder (usually `~/Downloads`). Move and rename them into the project, then `goto_url(project)`.
  - Don't click the grid tile's hover "More options" by coordinates: the hover buttons are hidden, so the click opens
    the tile's `/edit/` view instead.
  - Get each clip's `/edit/` URL by clicking its tile once and reading `page_info()['url']`. Choose the take you
    actually want: the grid can hold several takes with the same title.

## 7. Clean the watermarks
- Clips: the free [VOWatermarkRemover](https://github.com/karthikkrishnaswamysr/VOWatermarkRemover) removes Flow's
  sparkle by reverse alpha blending. Check every output; `delogo` is a last resort (blurry box).
- Stills: the mark sits in the bottom-right corner; a 16% centred crop (min zoom 1.06 if Ken-Burnsing) removes it.
  Clean a still **before** using it as a start frame, or Omni bakes a moving ghost of the mark into the clip.

## Checklist per submit
mode/model/resolution correct → cost read → URL has no `/edit/` → focus is the prompt box → **refcheck.py run: the
right references and Start frame are attached** → precheck.png looked at → ledger line written → submit.

## Uploads fail with 403? Check the account first (2026-11-20)
If the Flow URL has `/u/1/` or `/u/2/` (not the default Google account), video uploads fail with
`POST …/upload/v1/flow/upload/video/<project> 403 (Forbidden)` whatever the file. Use a Chrome profile where the
project's account is the default. Safe upload format we tested: H.264, yuv420p, 24 fps, 720p or 1080p, 4–8 s, with or
without AAC, `-movflags +faststart`.
