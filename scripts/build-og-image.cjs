// Renders the 1200×630 share preview (src/assets/og-image.png) from HTML with the site font.
// Run: node scripts/build-og-image.cjs — then rebuild the site so dist/ picks it up.
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('playwright');
const {root,src}=require('./lib/paths.cjs');

const font=pathToFileURL(path.join(src,'fonts/original/SUIT-Variable.woff2')).href;
const html=`<!doctype html><html lang="ko"><head><meta charset="utf-8"><style>
@font-face{font-family:SUIT;src:url('${font}') format('woff2');font-weight:100 900}
*{margin:0;box-sizing:border-box}
body{width:1200px;height:630px;background:#0c0f14;color:#fff;font-family:SUIT,sans-serif;padding:98px 76px 0;-webkit-font-smoothing:antialiased}
.kicker{font-size:22px;font-weight:800;letter-spacing:.01em;color:#a9c5ff}
h1{margin-top:58px;font-size:60px;font-weight:800;line-height:1.3;letter-spacing:-.02em;word-break:keep-all}
h1 em{font-style:normal;color:#a9c5ff}
.tags{margin-top:44px;font-size:25px;font-weight:500;color:#9aa3b2}
.tags span{margin:0 14px;color:#4b5363}
.rule{margin-top:52px;width:70px;height:4px;background:#a9c5ff}
.sign{margin-top:38px;font-size:24px;font-weight:800}
.sign span{margin:0 12px;font-weight:500;color:#9aa3b2}
</style></head><body>
<p class="kicker">HANUL · UX/UI DESIGNER</p>
<h1>복잡한 규칙을,<br><em>매일 쓰는 쉬운 화면으로.</em></h1>
<p class="tags">현장 안전 기록<span>/</span>iOS 출시 앱<span>/</span>ERP 대시보드<span>/</span>디자인 시스템</p>
<div class="rule"></div>
<p class="sign">이한울<span>|</span>UX/UI Portfolio</p>
</body></html>`;

(async()=>{
 const browser=await chromium.launch();
 const page=await browser.newPage({viewport:{width:1200,height:630},deviceScaleFactor:1});
 await page.setContent(html,{waitUntil:'load'});
 await page.evaluate(()=>document.fonts.ready);
 const out=path.join(root,'src/assets/og-image.png');
 await page.screenshot({path:out,clip:{x:0,y:0,width:1200,height:630}});
 await browser.close();
 console.log('Wrote',path.relative(root,out));
})().catch(e=>{console.error(e);process.exitCode=1;});
