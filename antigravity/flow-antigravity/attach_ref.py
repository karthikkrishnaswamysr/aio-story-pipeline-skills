# Attach ONE reference image to the Flow prompt, and FAIL LOUDLY if it can't.
# Copy this file, set NAME to the asset's exact title as shown in the Flow grid (e.g. "Chunky toy self-checkout kiosk"),
# run with bu.cmd. Run it once per reference, BEFORE typing the prompt. If it prints FAIL, STOP: do not submit.
NAME = "EXACT ASSET TITLE HERE"

import json

def rect_of(expr):
    r = js("(()=>{const e=%s;if(!e)return '';const b=e.getBoundingClientRect();return JSON.stringify([b.x+b.width/2,b.y+b.height/2,b.width])})()" % expr)
    return json.loads(r) if r else None

BAR_IMGS = """(()=>{const box=[...document.querySelectorAll('textarea,[contenteditable=true]')].filter(e=>e.getBoundingClientRect().width>0).pop();if(!box)return -1;let bar=box;for(let k=0;k<8&&bar.parentElement;k++){bar=bar.parentElement;if((bar.innerText||'').indexOf('arrow_forward')>=0)break}return [...bar.querySelectorAll('img')].filter(i=>i.getBoundingClientRect().width>0).length})()"""
SEARCH = "document.querySelector('input[placeholder=\"Search assets\"],input[aria-label=\"Search assets\"]')"

def fail(msg):
    press_key('Escape')
    print("FAIL:", msg)
    print("STOP. Do not submit. Tell the user.")
    raise SystemExit(2)

before = int(js(BAR_IMGS))
print("refs in prompt bar before:", before)

# 1. Open the picker with a REAL click (element.click() does not open it).
if not rect_of(SEARCH):
    add = rect_of("document.querySelector('button[aria-label=\"Add ingredients to the prompt box\"]')")
    if not add: fail("Add-ingredients (+) button not found")
    click_at_xy(add[0], add[1]); wait(2)
s = rect_of(SEARCH)
if not s: fail("picker did not open")

# 2. Switch the picker's category to "All". It remembers the last tab (e.g. Videos), which hides images.
cat = rect_of("[...document.querySelectorAll('*')].find(e=>e.children.length<4&&(e.innerText||'').trim()==='All'&&e.getBoundingClientRect().width>0&&e.getBoundingClientRect().x<%d)" % int(s[0] - s[2] / 2))
if not cat: fail("could not find the 'All' category in the picker")
click_at_xy(cat[0], cat[1]); wait(1)

# 3. Type the name into the SEARCH box only (verify focus first, so it never types into the prompt).
s = rect_of(SEARCH)
click_at_xy(s[0], s[1]); wait(0.3)
js("(()=>{const i=%s;i.focus();i.select();return 1})()" % SEARCH)
focused = js("(()=>{const i=%s;return String(document.activeElement===i)})()" % SEARCH)
if focused != "true": fail("search box not focused; refusing to type")
type_text(NAME); wait(2.5)
val = js("(()=>%s.value)()" % SEARCH)
if val.strip() != NAME.strip(): fail("search box shows %r, expected %r" % (val, NAME))

# 4. Results must exist.
res = js("""(()=>{const i=%s;const r=i.getBoundingClientRect();let p=i;for(let k=0;k<12&&p.parentElement;k++){p=p.parentElement;if(p.getBoundingClientRect().height>300)break}
const t=(p.innerText||'');if(t.indexOf('No assets found')>=0)return '[]';
return JSON.stringify([...p.querySelectorAll('img')].filter(e=>{const b=e.getBoundingClientRect();return b.width>40&&b.y>r.y+20}).map(e=>{const b=e.getBoundingClientRect();const lab=(e.closest('button,[role=button],[role=option]')||e).getAttribute('aria-label')||e.alt||'';return [b.x+b.width/2,b.y+b.height/2,lab.slice(0,60)]}))})()""" % SEARCH)
results = json.loads(res)
print("results:", [r[2] for r in results][:6])
if not results: fail("no asset found for %r (check the exact title in the grid)" % NAME)
exact = [r for r in results if NAME.lower()[:20] in r[2].lower()] or results
if len(results) > 1 and exact is results:
    print("WARNING: several results and none matched the title text; taking the first. Check precheck.png.")
x, y, lab = exact[0]
click_at_xy(x, y); wait(1.5)

# 5. Confirm with "Add to prompt" if Flow shows it.
addp = rect_of("[...document.querySelectorAll('button,[role=button]')].find(e=>/Add to prompt/i.test(e.innerText||'')&&e.getBoundingClientRect().width>0)")
if addp:
    click_at_xy(addp[0], addp[1]); wait(1.5)
if rect_of(SEARCH):
    press_key('Escape'); wait(0.8)

# 6. Verify that the prompt bar now has one more reference thumbnail.
after = int(js(BAR_IMGS))
capture_screenshot('attach.png', max_dim=1600)
if after != before + 1:
    print("FAIL: prompt bar refs went %d -> %d (expected %d). Look at attach.png" % (before, after, before + 1))
    print("STOP. Do not submit.")
    raise SystemExit(3)
print("OK: attached %r. Prompt bar refs: %d. Look at attach.png to confirm it's the right image." % (lab or NAME, after))
