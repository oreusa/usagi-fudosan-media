/* 12/17 新しい設計 v2 の一覧：チップで絞る（すぐ）・言葉で探す・分野の「N件 >」で全部・♡ 保存（tn_saved）・下のメニュー */
(function(){var D=document,$=function(s,r){return(r||D).querySelector(s)},$$=function(s,r){return[].slice.call((r||D).querySelectorAll(s))};
var cards=$$(".c"),chips=$$(".chip"),secs=$$(".sec"),cur="all",words=[],G=null,PFX=null;
function toast(t){var e=D.createElement("div");e.className="toast";e.textContent=t;D.body.appendChild(e);setTimeout(function(){e.remove()},1800)}
/* 見た日で「今週末・まもなく終了・これから」を数え直す（作った日ではなく） */
var T=new Date();T.setHours(0,0,0,0);function P(s){var a=(s||"").split("-");return a.length<3?null:new Date(+a[0],a[1]-1,+a[2])}
var sat=new Date(T);sat.setDate(T.getDate()+((6-T.getDay()+7)%7));if(T.getDay()===0)sat.setDate(T.getDate()-1);var sun=new Date(sat);sun.setDate(sat.getDate()+1);
if(!D.body.dataset.l)cards.forEach(function(c){var s=P(c.dataset.s),e=P(c.dataset.e),f=[];if(!s||!e)return;
 if(e<T){c.dataset.gone="1"}
 if(s<=sun&&e>=sat)f.push("we");if(s<=T&&e>=T&&(e-T)/864e5<=7)f.push("end");if(/\bfree\b/.test(c.dataset.f))f.push("free");if(s>T)f.push("soon");var TM=new Date(T);TM.setDate(T.getDate()+1);if(s<=T&&e>=T)f.push("today");if(s<=TM&&e>=TM)f.push("tom");c.dataset.f=f.join(" ")});
/* 言葉 → チップ（「今週末 無料 京都」など） */
var KT=D.body.dataset.l==="kaiten",MAP=KT?[[/これから|近日|予定/,"soon"],[/初出店|初上陸|1号店|初/,"first"],[/閉店|閉まる/,"close"],[/開いた|オープンした/,"done"]]:[[/今週末|週末|土日/,"we"],[/無料|タダ|0円/,"free"],[/もうすぐ終わ|まもなく終|最終/,"end"],[/これから|近日/,"soon"]],PF=["大阪","京都","兵庫","奈良","滋賀","和歌山"];
function match(c){if(c.dataset.gone)return false;if(PFX&&c.dataset.p!==PFX)return false;
 if(cur!=="all"){if(cur.indexOf("p:")===0){if(c.dataset.p!==cur.slice(2))return false}else if(cur.indexOf("g:")===0){if(c.dataset.gn!==cur.slice(2))return false}else if(!cur.split(",").every(function(k){return(" "+c.dataset.f+" ").indexOf(" "+k+" ")>=0}))return false}
 if(G&&c.dataset.k!==G)return false;
 return words.every(function(w){return c.dataset.q.indexOf(w)>=0||c.dataset.p===w})}
function draw(){if(!$("#qn"))return;var n=0;secs.forEach(function(s){var k=0;$$(".c",s).forEach(function(c){var ok=match(c);c.hidden=!ok;if(ok)k++});s.hidden=!k||(G&&(","+G+",").indexOf(","+s.dataset.g+",")<0);var nn=$(".n",s);if(nn)nn.textContent=k;if(!s.hidden)n+=k});
 $("#qn").textContent=n;$(".none").hidden=n>0;
 chips.forEach(function(b){var on=b.dataset.c===cur||cur.split(",").indexOf(b.dataset.c)>=0||(PFX&&b.dataset.c==="p:"+PFX);b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});
 D.body.classList.toggle("grid",!!G||words.length>0)}
chips.forEach(function(b){b.onclick=function(){if(PFX&&b.dataset.c==="p:"+PFX){PFX=null;draw();return}cur=(cur===b.dataset.c&&cur!=="all")?"all":b.dataset.c;draw()}});
/* 分野の「N件 >」：その分野だけを並べて見る */
$$(".more").forEach(function(a){a.onclick=function(e){e.preventDefault();G=G===a.dataset.g?null:a.dataset.g;draw();scrollTo({top:0});history.replaceState(null,"",G?"?g="+G:location.pathname)}});
var qg=/[?&]g=([\w,]+)/.exec(location.search);if(qg)G=qg[1];var qp=/[?&]p=([^&]+)/.exec(location.search);if(qp)cur="p:"+decodeURIComponent(qp[1]);var qc=/[?&]c=((?:we|free|end|soon|first|close|done|today|tom)(?:,(?:we|free|end|today|tom))*)\b/.exec(location.search);if(qc)cur=qc[1];
/* 12/18 1店ページの「東京のこれから開くお店をぜんぶ見る」＝?w=soon&p=東京：これからのチップを選び、府県でも絞る */
var qw=/[?&]w=(soon|done|close)\b/.exec(location.search);if(qw){if(qp)PFX=decodeURIComponent(qp[1]);cur=qw[1]}
/* 言葉で探す */
var sp=$("button#q"),sf=$(".sf"),qi=$("#qi");
function openQ(){if(!sf){location.href="/odekake#q";return}sp.hidden=true;sf.hidden=false;qi.focus()}
function closeQ(){sf.hidden=true;sp.hidden=false;qi.value="";words=[];draw();setQ("")}
if(sp){sp.onclick=openQ;$("#qx").onclick=closeQ}
if(qi)qi.addEventListener("input",function(){var t=qi.value.trim();cur="all";
 MAP.forEach(function(m){if(m[0].test(t)){cur=m[1];t=t.replace(m[0]," ")}});
 PF.forEach(function(p){if(t.indexOf(p)>=0&&cur==="all"){cur="p:"+p;t=t.replace(p," ")}});
 words=t.split(/[\s　]+/).filter(function(w){return w&&w.length>0});draw();setQ(qi.value.trim())});
/* 12/18 打った言葉をアドレスに残す（1件を見て戻っても消えない） */
function setQ(v){try{var u=new URL(location.href);if(v)u.searchParams.set("q",v);else u.searchParams.delete("q");history.replaceState(history.state,"",u.pathname+u.search+u.hash)}catch(e){}}
if(qi&&sf){var q0=null;try{q0=new URL(location.href).searchParams.get("q")}catch(e){}if(q0){sp.hidden=true;sf.hidden=false;qi.value=q0;qi.dispatchEvent(new Event("input"))}}
/* ♡ 保存 */
function svGet(){try{return JSON.parse(localStorage.getItem("tn_saved")||"[]")}catch(e){return[]}}
function svPut(L){try{localStorage.setItem("tn_saved",JSON.stringify(L.slice(-80)))}catch(e){}}
function mark(){var L=svGet();$$(".hr").forEach(function(b){var o=L.some(function(x){return x.u===b.dataset.u});b.classList.toggle("on",o);b.setAttribute("aria-pressed",o)})}
$$(".hr").forEach(function(b){b.onclick=function(e){e.preventDefault();e.stopPropagation();var c=b.closest(".c"),L=svGet(),o=L.some(function(x){return x.u===b.dataset.u});
 L=L.filter(function(x){return x.u!==b.dataset.u});if(!o)L.push({u:b.dataset.u,t:b.dataset.t,k:b.dataset.kk||"o",s:c.dataset.s,e:c.dataset.e});svPut(L);mark();
 if(!o){b.classList.remove("pop");void b.offsetWidth;b.classList.add("pop");toast("保存しました（下の「保存」に出ます）")}}});mark();
/* 下のメニュー：保存・メニュー・さがす */
var sh=$("#hozon");function sheet(h){sh.classList.remove("mnu");sh.innerHTML=h;sh.hidden=false}
D.addEventListener("click",function(e){if(!sh.hidden&&!sh.contains(e.target)&&!e.target.closest(".nav"))sh.hidden=true});
$$(".nav a").forEach(function(a){var n=a.dataset.n;if(n==="find")a.onclick=function(e){e.preventDefault();scrollTo({top:0});openQ()};
 if(n==="save")a.onclick=function(e){e.preventDefault();var L=svGet().slice().reverse();sheet("<h2>保存</h2>"+(L.length?L.map(function(x){return'<a href="'+x.u+'">'+(x.t||x.u).replace(/</g,"&lt;")+"</a>"}).join(""):"<p>♡を押すと、ここに出ます。</p>"))};
 if(n==="mine")a.onclick=function(e){e.preventDefault();var P=/kanto/.test(location.hostname)?["東京","神奈川","千葉","埼玉","茨城","栃木","群馬"]:["大阪","京都","兵庫","奈良","滋賀","和歌山"];
  sheet("<h2>わたしの街</h2><p>府県を選ぶと、その府県のおでかけだけを出します。</p>"+P.map(function(p){return'<a href="/odekake?p='+encodeURIComponent(p)+'">'+p+"</a>"}).join("")+'<a href="/?ab=old#mine">市・区まで選ぶ</a>')};
 if(n==="menu")a.onclick=function(e){e.preventDefault();menu()}});
/* 12/18 下のメニューの作り直し（手本スレッド menu-v3・owner「ホームとかメニューとか分かりやすい？」）：見出しで分け、季節は時期の物だけ。
   ページの一覧（.ix.nv）は使わない＝一覧に昔の項目が戻ってもメニューには出ない。数は表紙を作った時の本当の数（/shin/menu.json） */
var KAN=/kanto/.test(location.hostname),AR=KAN?"関東":"関西",MJ=null;
function IC(d){return'<span class="mi"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#17703d" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+d+"</svg></span>"}
function CC(h,ic,t,s){return'<a class="mc" href="'+h+'">'+IC(ic)+"<span><b>"+t+"</b>"+(s?"<small>"+s+"</small>":"")+"</span></a>"}
function menu(){var ME=null;try{var mm=JSON.parse(localStorage.getItem("tn_mine")||"null");if(mm&&mm[0])ME=String(mm[0]).replace(/[<>"&]/g,"")}catch(e){}var m=T.getMonth()+1,dd=T.getDate(),Y=function(a,b){var x=m*100+dd;return a<=b?x>=a&&x<=b:x>=a||x<=b};
 /* 12/18 owner「スッキリしてない・デザインなくない？」→ 写真の大きい入口3つ＋1本の一覧（灰色の箱・チップの段・小見出し6つをやめた） */
 var md=function(d){return(d.getMonth()+1)+"/"+d.getDate()},J=MJ||{},P=J.ph||{},oth=KAN?"https://kansai.townnote.app":"https://kanto.townnote.app",pth=/^\/[a-z-]*\/?$/.test(location.pathname)?location.pathname:"/";
 var A='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#9a9a9a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>';
 /* 12/18 19:35 手本 menu-v7c（伏せ採点で勝ち）：写真は「おでかけ」1枚（2:1）・線のピル・明朝19pxの行と右に答え・段は「この冬・お店」「家と土地」・除夜の鐘/初詣/ごみは出さない・灰色の箱をやめた */
 var R=function(h,t,s){return'<a href="'+h+'"><b>'+t+"</b>"+(s?"<small>"+s+"</small>":"")+"</a>"};
 var X='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1c1c1c" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
 /* 12/19 5:10 手本 menu12（伏せ採点で本番65→90）：4分野の大きなガラスの行＋おでかけの「いつ」の板＋下に保存・わたしの街・サイトについて。ジャンルの一覧は外した（ホームの輪とおでかけのページで選ぶ） */
 var C4=function(h,c,bg,d,t,s){return'<a class="r12" href="'+h+'" style="box-shadow:inset 4px 0 0 '+c+',0 6px 20px rgba(30,50,70,.08)"><span class="ic12" style="background:'+bg+'"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="'+c+'" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+d+'</svg></span><span class="t12"><b style="color:'+c+'">'+t+'</b><small>'+s+'</small></span><span class="ar12" aria-hidden="true">›</span></a>'};
 var h='<div class="mn m12"><div class="hd12"><b>メニュー</b><button type="button" class="mx" aria-label="閉じる">'+X+'</button></div>'
 +'<a class="sp12" href="/odekake#q"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#1d1d1f" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>行きたい所・お店・街の名前</a>'
 +'<div class="b12">'+C4("/odekake","#2f6b4f","#e9f1eb",'<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',"おでかけ","催し・名所・イルミ")
 +'<div class="pn12"><p>おでかけを いつで探す</p><div class="pl12"><a href="/odekake?c=today">今日</a><a href="/odekake?c=tom">明日</a><a href="/odekake?c=we">今週末 '+sat.getDate()+"・"+sun.getDate()+'</a><a href="/odekake?c=end">終わる間近</a></div></div>'
 +C4("/kaiten","#b4532a","#f8ece4",'<path d="M4 10h16l-1.5-5h-13z"/><path d="M5 10v10h14V10"/><path d="M10 20v-5h4v5"/>',"開店・閉店","新しいお店と閉まるお店")
 +C4("/okaimono","#9a6b0c","#f8f1de",'<path d="M6 8h12l-1 12H7z"/><path d="M9 8a3 3 0 0 1 6 0"/>',"おかいもの","日用品のいちばん安い所")
 +C4("/fudosan-list","#2b4c7e","#e8eef6",'<path d="M4 11l8-7 8 7"/><path d="M6 10v10h12V10"/>',"家と土地","地価・売る・解体の補助")+'</div>'
 +'<div class="sm12"><a href="#hozon" data-go="save"><i aria-hidden="true">♡</i>保存</a><a href="/#mine"><i aria-hidden="true">◎</i>わたしの街</a><a href="/about"><i aria-hidden="true">ⓘ</i>サイトについて</a></div></div>';
 sheet(h);sh.classList.add("mnu");sh.scrollTop=0;var nv=$$(".nav a"),was=nv.filter(function(x){return x.classList.contains("on")});nv.forEach(function(x){x.classList.toggle("on",x.dataset.n==="menu")});
 var back=function(){nv.forEach(function(x){x.classList.toggle("on",was.indexOf(x)>=0)})};var x=$(".mx",sh);if(x)x.onclick=function(){sh.hidden=true;sh.classList.remove("mnu");back()};var sv=$("[data-go=save]",sh);if(sv)sv.onclick=function(e){e.preventDefault();sh.hidden=true;sh.classList.remove("mnu");back();var n=$(".nav a[data-n=save]");if(n)n.click()};
 var ob=new MutationObserver(function(){if(sh.hidden||!sh.classList.contains("mnu")){back();ob.disconnect()}});ob.observe(sh,{attributes:true,attributeFilter:["hidden","class"]})}
try{fetch("/shin/menu.json",{cache:"no-cache"}).then(function(r){return r.ok?r.json():null}).then(function(j){MJ=j}).catch(function(){})}catch(e){}
/* 表紙のタブ（今日・今週末は中で切り替え） */
$$(".tab[data-tab]").forEach(function(t){if(t.getAttribute("href")!=="#")return;t.onclick=function(e){e.preventDefault();var k=t.dataset.tab;
 $$(".tab[role=tab]").forEach(function(x){var on=x===t;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});
 $$(".sec[data-tab]").forEach(function(s){s.hidden=s.dataset.tab!==k})}});
if(location.hash==="#q"&&sp)setTimeout(openQ,50);
draw();
})();

/* 12/19 数える：v2 のページ（ホーム・一覧・1件）は shin.js を読まず、12/17〜「来た元」「表示」が送られていなかった（関西の来た人 63→13）。shin.js と同じ数え方を count.js で */
try{if(!window.SHIN_COUNT&&!document.querySelector("script[src*=\"/shin/count.js\"]")){var _cs=document.createElement("script");_cs.src="/shin/count.js?v=1";_cs.defer=true;document.head.appendChild(_cs)}}catch(e){}
