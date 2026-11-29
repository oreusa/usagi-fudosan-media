// 文字の板を透明PNGに（3段の字：明朝の見出し・Jostの英字・角ゴの説明）
const {chromium}=require('playwright');const fs=require('fs');
const F='file:///home/user/usagi-fudosan-media/tools/fonts/';
const css=`@font-face{font-family:M;src:url(${F}ShipporiMincho-Bold.ttf)}@font-face{font-family:MM;src:url(${F}ShipporiMincho-Medium.ttf)}
@font-face{font-family:J;src:url(${F}Jost-VF.ttf)}@font-face{font-family:G;src:url(${F}ZenKakuGothicNew-Bold.ttf)}
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden}
.c{position:absolute;left:0;right:0;text-align:center;color:#fff}
.sh{text-shadow:0 2px 14px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.55)}
.en{font-family:J;font-weight:500;letter-spacing:.42em;font-size:30px;text-indent:.42em}
.kk{font-family:MM;font-size:40px;letter-spacing:.12em}
.big{font-family:M;font-size:128px;letter-spacing:.14em;text-indent:.14em;line-height:1.1}
.line{font-family:M;font-size:56px;letter-spacing:.1em;text-indent:.1em;line-height:1.55}
.rule{width:64px;height:1.5px;background:rgba(255,255,255,.85);margin:26px auto}
.card{position:absolute;left:90px;right:90px;top:1010px;background:rgba(8,8,12,.74);border-radius:6px;padding:40px 46px;font-family:G;color:#fff}
.r{display:flex;gap:28px;font-size:42px;line-height:1.35;margin:14px 0}.r b{font-family:J;font-weight:500;font-size:26px;letter-spacing:.3em;width:150px;padding-top:10px;color:#e9c79a}
.r small{display:block;font-size:28px;opacity:.75}`;
const pages=JSON.parse(fs.readFileSync(process.argv[2]));
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
for(const [name,html] of Object.entries(pages)){await p.setContent(`<html><head><style>${css}</style></head><body>${html}</body></html>`);
await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
await p.screenshot({path:process.argv[3]+'/'+name+'.png',omitBackground:true});}
await b.close();})();
