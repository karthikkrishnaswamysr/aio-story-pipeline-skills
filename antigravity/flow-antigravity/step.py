# Example browser step. Write each step as a small file like this, then run:  bu.cmd step.py
for t in list_tabs():
    print(t.get('title', '')[:50], '|', t.get('url', '')[:90], '|', t.get('targetId'))
capture_screenshot('step.png', max_dim=1200)
