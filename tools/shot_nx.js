// 12/4 不動産・おかいもの・開店閉店・表紙の新しい形（?nx=1）を本番で撮る：関西・関東 × スマホ・PC × 昼・夜。
// node tools/shot_nx.js <出力フォルダ> [nx の値（1＝新しい形・0＝前の形）]
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,nx='1']=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const log=[];
for(const [rg,host] of [['l','https://kansai.townnote.app'],['t','https://kanto.townnote.app']])for(const pg of ['/','/fudosan-list','/okaimono','/kaiten'])for(const [dv,w,h] of [['sp',390,844],['pc',1280,900]])for(const nt of ['d','n']){
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1});const p=await c.newPage();const er=[];p.on('pageerror',e=>er.push(e.message));
  await p.addInitScript(([nt])=>{try{localStorage.setItem('usagi_theme',nt==='n'?'night':'day')}catch(e){}},[nt]);
  try{await p.goto(host+pg+'?nx='+nx,{waitUntil:'networkidle',timeout:60000})}catch(e){er.push(''+e)}await p.waitForTimeout(1500);
  await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,120))}scrollTo(0,0)});await p.waitForTimeout(900);
  const im=await p.evaluate(()=>{const a=[...document.images].filter(i=>i.offsetParent&&i.complete);return [a.length,a.filter(i=>!i.naturalWidth).length]});
  const nm=`${rg}${pg.replace(/\//g,'_')||'_'}-${dv}-${nt}`;await p.screenshot({path:`${out}/${nm}.jpg`,fullPage:true,type:'jpeg',quality:70});
  log.push(`${nm} imgs=${im[0]} broken=${im[1]} err=${er.join(' | ').slice(0,300)}`);await c.close()}
fs.writeFileSync(`${out}/log.txt`,log.join('\n')+'\n');console.log(log.join('\n'));await b.close()})();
