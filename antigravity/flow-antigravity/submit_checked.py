# The ONLY allowed way to click "Start generation" (stills and clips).
# Copy, set EXPECTED_REFS to the number of references this shot must have, run with bu.cmd.
# It refuses to submit unless the prompt bar holds exactly that many reference thumbnails, the prompt is filled,
# and the URL has no /edit/.
EXPECTED_REFS = 1

import json
url = page_info().get("url", "")
state = json.loads(js("""(()=>{const box=[...document.querySelectorAll('textarea,[contenteditable=true]')].filter(e=>e.getBoundingClientRect().width>0).pop();if(!box)return JSON.stringify({err:'no prompt box'});let bar=box;for(let k=0;k<8&&bar.parentElement;k++){bar=bar.parentElement;if((bar.innerText||'').indexOf('arrow_forward')>=0)break}
const refs=[...bar.querySelectorAll('img')].filter(i=>i.getBoundingClientRect().width>0).length;
const chip=(bar.innerText||'').split(String.fromCharCode(10)).map(s=>s.trim()).find(l=>/Nano Banana|Video|Image|Omni|Veo/.test(l))||'';
const go=bar.querySelector('button[aria-label="Start generation"]');const g=go?go.getBoundingClientRect():null;
return JSON.stringify({refs:refs,chip:chip,prompt:(box.value||box.innerText||'').trim().length,go:g?[g.x+g.width/2,g.y+g.height/2]:null})})()"""))
print("URL:", url)
print("STATE:", state)
capture_screenshot('precheck.png', max_dim=1600)
problems = []
if "/edit/" in url: problems.append("URL is an /edit/ page (its prompt spends credits on an existing clip)")
if state.get("err"): problems.append(state["err"])
if state.get("refs") != EXPECTED_REFS: problems.append("refs attached = %s, expected %d" % (state.get("refs"), EXPECTED_REFS))
if not state.get("prompt"): problems.append("prompt is empty")
if not state.get("go"): problems.append("Start generation button not found")
if problems:
    print("REFUSED TO SUBMIT:", "; ".join(problems))
    print("Fix with attach_ref.py, then run this again. Do not click submit any other way.")
    raise SystemExit(4)
click_at_xy(state["go"][0], state["go"][1])
print("SUBMITTED with %d refs (%s). Screenshot: precheck.png" % (EXPECTED_REFS, state.get("chip")))
