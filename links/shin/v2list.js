/* 12/17 新しい設計 v2 の一覧：チップで絞る（すぐ）・言葉で探す・分野の「N件 >」で全部・♡ 保存（tn_saved）・下のメニュー */
(function(){var D=document,$=function(s,r){return(r||D).querySelector(s)},$$=function(s,r){return[].slice.call((r||D).querySelectorAll(s))};
var cards=$$(".c"),chips=$$(".chip"),secs=$$(".sec"),cur="all",words=[],G=null,PFX=null;
function toast(t){var e=D.createElement("div");e.className="toast";e.textContent=t;D.body.appendChild(e);setTimeout(function(){e.remove()},1800)}
/* 見た日で「今週末・まもなく終了・これから」を数え直す（作った日ではなく） */
var T=new Date();T.setHours(0,0,0,0);function P(s){var a=(s||"").split("-");return a.length<3?null:new Date(+a[0],a[1]-1,+a[2])}
var sat=new Date(T);sat.setDate(T.getDate()+((6-T.getDay()+7)%7));if(T.getDay()===0)sat.setDate(T.getDate()-1);var sun=new Date(sat);sun.setDate(sat.getDate()+1);
if(!D.body.dataset.l)cards.forEach(function(c){var s=P(c.dataset.s),e=P(c.dataset.e),f=[];if(!s||!e)return;
 if(e<T){c.dataset.gone="1"}
 if(s<=sun&&e>=sat)f.push("we");if(s<=T&&e>=T&&(e-T)/864e5<=7)f.push("end");if(/\bfree\b/.test(c.dataset.f))f.push("free");if(s>T)f.push("soon");c.dataset.f=f.join(" ")});
/* 言葉 → チップ（「今週末 無料 京都」など） */
var KT=D.body.dataset.l==="kaiten",MAP=KT?[[/これから|近日|予定/,"soon"],[/初出店|初上陸|1号店|初/,"first"],[/閉店|閉まる/,"close"],[/開いた|オープンした/,"done"]]:[[/今週末|週末|土日/,"we"],[/無料|タダ|0円/,"free"],[/もうすぐ終わ|まもなく終|最終/,"end"],[/これから|近日/,"soon"]],PF=["大阪","京都","兵庫","奈良","滋賀","和歌山"];
function match(c){if(c.dataset.gone)return false;if(PFX&&c.dataset.p!==PFX)return false;
 if(cur!=="all"){if(cur.indexOf("p:")===0){if(c.dataset.p!==cur.slice(2))return false}else if(cur.indexOf("g:")===0){if(c.dataset.gn!==cur.slice(2))return false}else if((" "+c.dataset.f+" ").indexOf(" "+cur+" ")<0)return false}
 if(G&&c.dataset.k!==G)return false;
 return words.every(function(w){return c.dataset.q.indexOf(w)>=0||c.dataset.p===w})}
function draw(){if(!$("#qn"))return;var n=0;secs.forEach(function(s){var k=0;$$(".c",s).forEach(function(c){var ok=match(c);c.hidden=!ok;if(ok)k++});s.hidden=!k||(G&&s.dataset.g!==G);var nn=$(".n",s);if(nn)nn.textContent=k;if(!s.hidden)n+=k});
 $("#qn").textContent=n;$(".none").hidden=n>0;
 chips.forEach(function(b){var on=b.dataset.c===cur||(PFX&&b.dataset.c==="p:"+PFX);b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});
 D.body.classList.toggle("grid",!!G||words.length>0)}
chips.forEach(function(b){b.onclick=function(){if(PFX&&b.dataset.c==="p:"+PFX){PFX=null;draw();return}cur=(cur===b.dataset.c&&cur!=="all")?"all":b.dataset.c;draw()}});
/* 分野の「N件 >」：その分野だけを並べて見る */
$$(".more").forEach(function(a){a.onclick=function(e){e.preventDefault();G=G===a.dataset.g?null:a.dataset.g;draw();scrollTo({top:0});history.replaceState(null,"",G?"?g="+G:location.pathname)}});
var qg=/[?&]g=(\w+)/.exec(location.search);if(qg)G=qg[1];var qp=/[?&]p=([^&]+)/.exec(location.search);if(qp)cur="p:"+decodeURIComponent(qp[1]);var qc=/[?&]c=(we|free|end|soon|first|close|done)\b/.exec(location.search);if(qc)cur=qc[1];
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
var sh=$("#hozon");function sheet(h){sh.innerHTML=h;sh.hidden=false}
D.addEventListener("click",function(e){if(!sh.hidden&&!sh.contains(e.target)&&!e.target.closest(".nav"))sh.hidden=true});
$$(".nav a").forEach(function(a){var n=a.dataset.n;if(n==="find")a.onclick=function(e){e.preventDefault();scrollTo({top:0});openQ()};
 if(n==="save")a.onclick=function(e){e.preventDefault();var L=svGet().slice().reverse();sheet("<h2>保存</h2>"+(L.length?L.map(function(x){return'<a href="'+x.u+'">'+(x.t||x.u).replace(/</g,"&lt;")+"</a>"}).join(""):"<p>♡を押すと、ここに出ます。</p>"))};
 if(n==="mine")a.onclick=function(e){e.preventDefault();var P=/kanto/.test(location.hostname)?["東京","神奈川","千葉","埼玉","茨城","栃木","群馬"]:["大阪","京都","兵庫","奈良","滋賀","和歌山"];
  sheet("<h2>わたしの街</h2><p>府県を選ぶと、その府県のおでかけだけを出します。</p>"+P.map(function(p){return'<a href="/odekake?p='+encodeURIComponent(p)+'">'+p+"</a>"}).join("")+'<a href="/?ab=old#mine">市・区まで選ぶ（前の形）</a>')};
 if(n==="menu")a.onclick=function(e){e.preventDefault();var u=$(".ix.nv ul")||$(".ix ul");sheet("<h2>メニュー</h2>"+(u?u.innerHTML.replace(/<\/?li>/g,""):""))}});
/* 表紙のタブ（今日・今週末は中で切り替え） */
$$(".tab[data-tab]").forEach(function(t){if(t.getAttribute("href")!=="#")return;t.onclick=function(e){e.preventDefault();var k=t.dataset.tab;
 $$(".tab[role=tab]").forEach(function(x){var on=x===t;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});
 $$(".sec[data-tab]").forEach(function(s){s.hidden=s.dataset.tab!==k})}});
if(location.hash==="#q"&&sp)setTimeout(openQ,50);
draw();
})();
