"""Qualify isolated actual renderer functions; not full private report flow."""
import asyncio,json
from pathlib import Path
from playwright.async_api import async_playwright
root=Path("candidate")
expr=lambda x:"$"+chr(123)+x+chr(125)
app=root/"app.js"
s=app.read_text()
old=expr("event.connections_created")
assert s.count(old)==1
s=s.replace(old,expr("escapeHtml(event.connections_created)"))
app.write_text(s)
prime=root/"prime.js"
p=prime.read_text()
# Scope to list renderer only; detail metadata already uses textContent.
start=p.index("function renderReports(reports) {")
end=p.index("/** Updates the password",start)
fn=p[start:end]
helper="""const reportText = value => String(value ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
"""
for field in ("status","visibility"):
    old=expr("report."+field)
    assert fn.count(old)==1
    fn=fn.replace(old,expr("reportText(report."+field+")"))
p=p[:start]+helper+fn+p[end:]
prime.write_text(p)
escape=s[s.index("const escapeHtml = "):s.index("const safeHttpsUrl = ")]
renderer=s[s.index("function renderEvolution() {"):s.index("function renderContinuousModel() {")]
marker='<strong data-render-probe="inert">fixture text</strong>'
async def check(browser,engine):
    context=await browser.new_context(service_workers="block")
    await context.route("**/*",lambda r:r.abort())
    page=await context.new_page()
    await page.set_content('<div id="evolution"></div><ul id="reportList"></ul>')
    await page.evaluate("""([escape,renderer,reportFn,marker])=>{
      const el=id=>document.getElementById(id);
      const bindArtifactButtons=()=>{};
      const state={archive:{evolution:{events:[{id:'fixture',title:'Fixture',new_concepts:[],strengthened_concepts:[],connections_created:marker}]}}};
      eval(escape+renderer+'renderEvolution();');
      eval(reportFn+"renderReports([{id:'fixture',objective:'Fixture',status:marker,visibility:marker,created_at:'2026-01-01T00:00:00Z'}]);");
    }""",[escape,renderer,helper+fn,marker])
    assert await page.locator("[data-render-probe]").count()==0
    assert marker in await page.locator("#evolution").inner_text()
    assert (await page.locator("#reportList .muted").inner_text()).count(marker)==2
    await page.evaluate("""([escape,renderer,reportFn])=>{
      const el=id=>document.getElementById(id);
      const bindArtifactButtons=()=>{};
      const state={archive:{evolution:{events:[{id:'fixture',title:'Fixture',new_concepts:[],strengthened_concepts:[],connections_created:3}]}}};
      eval(escape+renderer+'renderEvolution();');
      eval(reportFn+"renderReports([{id:'fixture',objective:'Fixture',status:'VERIFIED',visibility:'OWNER',created_at:'2026-01-01T00:00:00Z'}]);");
    }""",[escape,renderer,helper+fn])
    assert "3 typed connections" in await page.locator("#evolution").inner_text()
    assert "VERIFIED · OWNER · 2026-01-01" in await page.locator("#reportList .muted").inner_text()
    print("PASS",engine,"isolated evolution count and private report list text rendering")
    await context.close()
async def main():
    async with async_playwright() as pw:
        for engine in ("chromium","webkit"):
            browser=await getattr(pw,engine).launch()
            try:await check(browser,engine)
            finally:await browser.close()
asyncio.run(main())
