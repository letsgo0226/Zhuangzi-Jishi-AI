from pathlib import Path
import sys, os
from playwright.sync_api import sync_playwright
p=Path(sys.argv[1]).resolve()
with sync_playwright() as w:
 b=w.chromium.launch(args=['--no-sandbox'],executable_path=os.environ.get('CHROMIUM_PATH'));page=b.new_page();page.set_content((p/'draft.html').read_text(encoding='utf8'),wait_until='load');page.evaluate('document.fonts.ready');page.pdf(path=str(p/'draft.pdf'),prefer_css_page_size=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="width:100%;text-align:center;font-size:9px;color:#555"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',print_background=True);b.close()
