/* 12/17 新しい設計 v2 の1件ページの動き：保存（♡・トップの「保存」と同じ tn_saved）・送る・あと何日を毎日の日付で・戻る */
(function(){var D=document;
function $(s){return D.querySelector(s)}
var p=location.pathname.replace(/\.html$/,""),h1=$(".sheet h1"),sh=$(".sheet");
function toast(t){var e=D.createElement("div");e.className="toast";e.textContent=t;D.body.appendChild(e);setTimeout(function(){e.remove()},1800)}
/* ♡ 保存 */
function svGet(){try{return JSON.parse(localStorage.getItem("tn_saved")||"[]")}catch(e){return[]}}
function svPut(L){try{localStorage.setItem("tn_saved",JSON.stringify(L.slice(-80)))}catch(e){}}
var hb=$(".hb.hh");
if(hb&&h1){var m=/^\/(o|kaiten|hatsumode|hatsuuri|christmas|toshikoshi|kawaru)\/([\w-]+)$/.exec(p);
 var it={u:p,t:(h1.firstChild&&h1.firstChild.nodeType===3?h1.firstChild.textContent:h1.textContent).trim().slice(0,60),k:m&&m[1]==="kaiten"?"k":"o"};
 if(sh&&sh.dataset.s){it.s=sh.dataset.s;it.e=sh.dataset.e||sh.dataset.s}
 function on(){return svGet().some(function(x){return x.u===p})}
 function draw(){var o=on();hb.classList.toggle("on",o);hb.setAttribute("aria-pressed",o);hb.setAttribute("aria-label",o?"保存をやめる":"保存する")}
 hb.onclick=function(){var o=on(),L=svGet().filter(function(x){return x.u!==p});if(!o)L.push(it);svPut(L);draw();if(!o){hb.classList.remove("pop");void hb.offsetWidth;hb.classList.add("pop");toast("保存しました（トップの「保存」に出ます）")}};draw()}
/* 送る */
var sb=$(".hb.hs");if(sb)sb.onclick=function(){var t=D.title.split("｜")[0];if(navigator.share){navigator.share({title:t,url:location.href}).catch(function(){})}else{try{navigator.clipboard.writeText(location.href);toast("アドレスを写しました")}catch(e){}}};
/* 戻る：このサイトから来た時は前のページへ */
var bk=$(".hb.hl");if(bk)bk.addEventListener("click",function(e){try{if(D.referrer&&new URL(D.referrer).origin===location.origin&&history.length>1){e.preventDefault();history.back()}}catch(x){}});
/* あと何日（作った日ではなく、見た日で） */
if(sh&&sh.dataset.s){var W="月火水木金土日",t=new Date();t.setHours(0,0,0,0);
 function P(s){var a=s.split("-");return new Date(+a[0],a[1]-1,+a[2])}
 function md(d){return(d.getMonth()+1)+"/"+d.getDate()+"（"+W[(d.getDay()+6)%7]+"）"}
 var s=P(sh.dataset.s),e=P(sh.dataset.e||sh.dataset.s),k=sh.dataset.k,c=$(".st .cd"),n=$(".now"),dd=function(a,b){return Math.round((b-a)/864e5)};
 if(c){var b=c.querySelector("b"),sp=c.querySelector("span");
  if(k==="kaiten"){var x=dd(t,s);b.textContent=x>0?"あと"+x+"日":x===0?"きょう":md(s)}
  else if(t<s){b.textContent="あと"+dd(t,s)+"日";sp.textContent=md(s)+(+e!==+s?"から":"")}
  else if(t<=e){var y=dd(t,e);b.textContent=y>0?"あと"+y+"日":"きょうまで";sp.textContent=md(e)+"まで"}
  else{b.textContent=md(s);sp.textContent="終わりました"}}
 if(k!=="kaiten"&&!(t>=s&&t<=e)&&n)n.remove();
 if(k==="kaiten"&&t<s&&n)n.remove()}
})();

/* 12/19 数える：v2 のページ（ホーム・一覧・1件）は shin.js を読まず、12/17〜「来た元」「表示」が送られていなかった（関西の来た人 63→13）。shin.js と同じ数え方を count.js で */
try{if(!window.SHIN_COUNT&&!document.querySelector("script[src*=\"/shin/count.js\"]")){var _cs=document.createElement("script");_cs.src="/shin/count.js?v=1";_cs.defer=true;document.head.appendChild(_cs)}}catch(e){}
