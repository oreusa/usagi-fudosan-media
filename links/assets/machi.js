/* 12/10 owner「人来ない・使う理由もない」→「わたしの街」：1店ページで街を1回えらぶと、次から開店・閉店の一覧の一番上にその街の新しいお店が出る（この端末だけ・送信しない） */
(function(){try{
var K="tn_machi",d=document,m=null;try{m=localStorage.getItem(K)}catch(e){}

var nx=d.querySelector(".sp-nx[data-city]");
if(nx){var c=nx.getAttribute("data-city");if(c){var b=d.createElement("button");b.type="button";b.className="al mc";b.setAttribute("data-k","1店｜わたしの街にする");
function lab(){b.textContent=(m===c)?("✓ "+c+" を「わたしの街」にしました（一覧の一番上に出ます）"):(c+" を「わたしの街」にする →");}
lab();b.onclick=function(){try{if(m===c){localStorage.removeItem(K);m=null}else{localStorage.setItem(K,c);m=c}}catch(e){}lab()};nx.appendChild(b)}}
var its=d.querySelectorAll("article.it[data-s]");
if(m&&its.length){var t=new Date(Date.now()+9*3600e3).toISOString().slice(0,10),soon=0,done=0,hit=[];
for(var i=0;i<its.length;i++){var a=its[i];if((a.getAttribute("data-s")||"").indexOf(m)<0)continue;hit.push(a);var dd=a.getAttribute("data-d")||"";if(dd>=t)soon++;else done++}
var box=d.createElement("section");box.className="mc-box";box.setAttribute("aria-label","わたしの街");
box.innerHTML='<b>わたしの街：'+m.replace(/[<>&"]/g,"")+'</b><span>これから開く '+soon+'件・開いた '+done+'件</span>'+(hit.length?'<button type="button" class="mc-on" data-k="一覧｜わたしの街だけ">この街だけ見る</button>':'')+'<button type="button" class="mc-x" data-k="一覧｜わたしの街をやめる">やめる</button>';
var p=its[0].parentNode;p.parentNode.insertBefore(box,p);
var bt=box.querySelector(".mc-on");if(bt)bt.onclick=function(){var q=d.getElementById("kq");if(q){if(q.value!==m){var v=d.querySelector('.seg button[data-v="'+(soon?"soon":"done")+'"]');if(v&&v.getAttribute("aria-pressed")!=="true")v.click();var al=d.querySelector('#kpref button[data-p=""],#kpref button:first-child');if(al&&al.getAttribute("aria-pressed")!=="true")al.click()}q.value=(q.value===m)?"":m;q.dispatchEvent(new Event("input"));bt.textContent=q.value?"ぜんぶ見る":"この街だけ見る";box.scrollIntoView({block:"start"})}};box.querySelector(".mc-x").onclick=function(){try{localStorage.removeItem(K)}catch(e){}box.remove();var q=d.getElementById("kq");if(q&&q.value===m){q.value="";q.dispatchEvent(new Event("input"))}};}
var st=d.createElement("style");st.textContent=".sp-nx .mc{width:100%;background:none;border:0;border-top:1px solid #EFEAE4;padding:11px 0 8px;font:700 13.5px 'Zen Kaku Gothic New',sans-serif;color:#2B2622;cursor:pointer}.mc-box{display:flex;flex-wrap:wrap;align-items:center;gap:6px 12px;margin:12px 0;padding:12px 14px;border:1px solid #E6E0D9;border-radius:14px;background:#fff;font-size:14px;color:#2B2622}.mc-box b{font-weight:700}.mc-box span{color:#7A5230;font-size:13px}.mc-box button{margin-left:auto;border:1px solid #2B2622;background:#fff;border-radius:99px;padding:6px 12px;font:700 12.5px 'Zen Kaku Gothic New',sans-serif;cursor:pointer}.mc-box .mc-x{margin-left:0;border-color:#D8D0C8;color:#8C7B6E}";d.head.appendChild(st);
}catch(e){}})();
