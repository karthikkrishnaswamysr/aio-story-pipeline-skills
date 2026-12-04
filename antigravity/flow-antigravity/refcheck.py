# Pre-submit check. Run AFTER the prompt is typed and references are added, BEFORE clicking submit:
#   bu.cmd refcheck.py
# Prints the mode chip, Start/End slot state, every image inside the prompt bar, the URL and the cost line,
# and saves a screenshot to precheck.png. Look at the screenshot too.
print("URL:", page_info().get("url"))
print(js("""(()=>{
const NL=String.fromCharCode(10);
const box=[...document.querySelectorAll('textarea,[contenteditable=true]')].filter(e=>e.getBoundingClientRect().width>0).pop();
if(!box)return JSON.stringify({error:'prompt box not found'});
let bar=box;
for(let k=0;k<8&&bar.parentElement;k++){bar=bar.parentElement;if((bar.innerText||'').indexOf('arrow_forward')>=0)break}
const lines=(bar.innerText||'').split(NL).map(s=>s.trim());
const chip=lines.find(l=>l.startsWith('Video')||l.startsWith('Image'))||'(chip not found)';
const imgs=[...bar.querySelectorAll('img')].filter(i=>i.getBoundingClientRect().width>0).map(i=>{const b=i.getBoundingClientRect();return [(i.alt||'(no alt)').slice(0,40),Math.round(b.x),Math.round(b.y),Math.round(b.width)]});
const slots=[...bar.querySelectorAll('button,[role=button]')].filter(b=>{const t=(b.innerText||'').trim();return t.startsWith('Start')||t.startsWith('End')}).map(b=>[(b.innerText||'').trim().slice(0,10),'images:'+b.querySelectorAll('img').length]);
const txt=(box.value||box.innerText||'').trim();
const body=document.body.innerText;const ci=body.indexOf('Generating will use');
return JSON.stringify({chip:chip,slots:slots,ref_images:imgs.length,imgs:imgs,prompt_chars:txt.length,prompt_start:txt.slice(0,60),cost:ci<0?'(open the settings chip to read cost)':body.slice(ci,ci+34)});
})()"""))
capture_screenshot('precheck.png', max_dim=1600)
print("Screenshot: precheck.png")
