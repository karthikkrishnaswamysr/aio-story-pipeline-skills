# Download ONE Flow clip. Copy this file per clip, edit the two lines below, then run:
#   bu.cmd <your copy>.py
# EDIT_URL = the clip's /edit/ URL (open the clip once and copy page_info()['url'], or click its tile).
# QUALITY  = "Original size" (the native take) or "Upscaled" (Flow's free 720p upscale of a 360p take; 0 credits).
EDIT_URL = "https://flow.google.com/project/PROJECT_ID/edit/CLIP_ID"
QUALITY = "Original size"

import os, time, glob
DL = os.path.join(os.path.expanduser("~"), "Downloads")   # your Chrome download folder
before = set(glob.glob(os.path.join(DL, "*.mp4")))
goto_url(EDIT_URL)
wait(3)
# The download button: aria-label "Download media" (icon text "download"), top-right of the /edit/ view.
print(js("""(()=>{const b=document.querySelector('button[aria-label="Download media"]');if(!b)return 'NO Download media button';b.click();return 'menu opened'})()"""))
wait(1.5)
# Menu items are role=menuitem buttons: "270p Animated GIF", "360p Original size", "720p Upscaled".
print(js("(()=>{const q=%r;const m=[...document.querySelectorAll('[role=menuitem]')].find(e=>(e.innerText||'').indexOf(q)>=0);if(!m)return 'NO menu item '+q+' | items: '+[...document.querySelectorAll('[role=menuitem]')].map(e=>e.innerText).join(' / ');m.click();return 'clicked '+m.innerText})()" % QUALITY))
new = []
for _ in range(60):  # wait up to ~60 s for the file to finish (no .crdownload left)
    wait(1)
    new = [f for f in set(glob.glob(os.path.join(DL, "*.mp4"))) - before]
    if new and not glob.glob(os.path.join(DL, "*.crdownload")):
        break
print("NEW FILES:", new if new else "none yet - check Chrome's download bar")
# Leave the editor the safe way (its prompt box spends credits).
goto_url(EDIT_URL.split("/edit/")[0])
