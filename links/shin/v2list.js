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
function draw(){if(!$("#qn"))return;var n=0;secs.forEach(function(s){var k=0;$$(".c",s).forEach(function(c){var ok=match(c);c.hidden=!ok;if(ok)k++});s.hidden=!k||(G&&s.dataset.g!==G);var nn=$(".n",s);if(nn)nn.textContent=k;if(!s.hidden)n+=k});
 $("#qn").textContent=n;$(".none").hidden=n>0;
 chips.forEach(function(b){var on=b.dataset.c===cur||cur.split(",").indexOf(b.dataset.c)>=0||(PFX&&b.dataset.c==="p:"+PFX);b.classList.toggle("on",on);b.setAttribute("aria-pressed",on)});
 D.body.classList.toggle("grid",!!G||words.length>0)}
chips.forEach(function(b){b.onclick=function(){if(PFX&&b.dataset.c==="p:"+PFX){PFX=null;draw();return}cur=(cur===b.dataset.c&&cur!=="all")?"all":b.dataset.c;draw()}});
/* 分野の「N件 >」：その分野だけを並べて見る */
$$(".more").forEach(function(a){a.onclick=function(e){e.preventDefault();G=G===a.dataset.g?null:a.dataset.g;draw();scrollTo({top:0});history.replaceState(null,"",G?"?g="+G:location.pathname)}});
var qg=/[?&]g=(\w+)/.exec(location.search);if(qg)G=qg[1];var qp=/[?&]p=([^&]+)/.exec(location.search);if(qp)cur="p:"+decodeURIComponent(qp[1]);var qc=/[?&]c=((?:we|free|end|soon|first|close|done|today|tom)(?:,(?:we|free|end|today|tom))*)\b/.exec(location.search);if(qc)cur=qc[1];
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
function menu(){var ME=null;try{var mm=JSON.parse(localStorage.getItem("tn_mine")||"null");if(mm&&mm[0])ME=String(mm[0]).replace(/[<>"&]/g,"")}catch(e){}var md=function(d){return(d.getMonth()+1)+"/"+d.getDate()},m=T.getMonth()+1,dd=T.getDate(),Y=function(a,b){var x=m*100+dd;return a<=b?x>=a&&x<=b:x>=a||x<=b};
 var J=MJ||{},w=md(sat)+"・"+sun.getDate(),oth=KAN?"https://kansai.townnote.app":"https://kanto.townnote.app",pth=/^\/[a-z-]*\/?$/.test(location.pathname)?location.pathname:"/";
 var h='<div class="mn"><div class="mt"><h2>メニュー</h2><button type="button" class="mx" aria-label="閉じる">✕</button></div>'
 +'<a class="mq" href="/odekake#q"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#1a1a1a" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>行きたい所・お店・街の名前</a>'
 +'<h3>エリア <span>いま見ているのは '+AR+'</span></h3><div class="msw"><a'+(KAN?' href="'+oth+pth+'"':' class="on" href="/"')+'>関西</a><a'+(KAN?' class="on" href="/"':' href="'+oth+pth+'"')+'>関東</a></div>'
 +'<h3>いつ行く？</h3><div class="mch"><a href="/ima">いま開いている</a><a href="/odekake?c=today">今日</a><a href="/odekake?c=tom">明日</a><a href="/odekake?c=we">今週末 '+w+'</a><a href="/odekake?c=end">まもなく終了</a></div>'
 +'<h3>しぼる</h3><div class="mch"><a href="/odekake?c=free">無料</a>'+(KAN?["東京","神奈川","千葉","埼玉"]:["大阪","京都","兵庫","奈良"]).map(function(p){return'<a href="/odekake?p='+encodeURIComponent(p)+'">'+p+"</a>"}).join("")+"</div>";
 var S=[];if(J.we_free)S.push(CC("/odekake?c=we,free",'<path d="M12 21s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.6-7 10-7 10z"/>',"今週末・無料",J.we_free+"件 行ける"));if(Y(1101,228))S.push(CC("/illumination",'<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/>',"イルミ",J.light?"光の名所 "+J.light+"か所":"光の名所"));
 if(Y(1101,1225))S.push(CC("/christmas",'<path d="M12 3l5 7h-3l4 6H6l4-6H7z"/><path d="M12 16v4"/>',"クリスマス","12/25まで"));
 if(Y(1001,1223))S.push(CC("/cake",'<rect x="4" y="11" width="16" height="9" rx="2"/><path d="M4 15c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 4 0M12 4v4"/>',"ケーキ予約","予約の締切"));
 if(Y(1201,1231))S.push(CC("/toshikoshi",'<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',"年越し","除夜の鐘"));
 if(Y(1201,115))S.push(CC("/hatsumode",'<path d="M3 6h18M5 10h14M7 6v14M17 6v14"/>',"初詣","1/1〜"));
 if(Y(1201,110))S.push(CC("/hatsuuri",'<path d="M5 8h14l-1 12H6z"/><path d="M9 8a3 3 0 0 1 6 0"/>',"初売り・福袋","開く時間"));
 if(Y(1001,1210))S.push(CC("/koyo",'<path d="M12 21V11M12 11c-4 0-7-3-7-7 4 0 7 3 7 7zM12 11c4 0 7-3 7-7-4 0-7 3-7 7z"/>',"紅葉","見ごろ"));
 if(S.length)h+="<h3>"+(m>=11||m<=2?"この冬":"いまの季節")+'</h3><div class="mg">'+S.join("")+"</div>";
 h+='<h3>お店と買い物</h3><div class="mg">'+CC("/kaiten",'<path d="M4 9l2-5h12l2 5M4 9h16v11H4zM10 20v-6h4v6"/>',"新しい店",J.kaiten_week!=null?AR+"で今週"+J.kaiten_week+"件":"開店・閉店")
 +(ME?CC("/kaiten?q="+encodeURIComponent(ME),'<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',ME+"の店","近くの開店・閉店"):"")+CC("/okaimono",'<path d="M7 7h10M7 12h10M7 17h6"/><rect x="4" y="3" width="16" height="18" rx="2"/>',"日用品の値段","安い店")
 +"</div>"
 +'<h3>くらし</h3><div class="mg">'+(Y(1201,110)?CC("/nenmatsu",'<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13"/>',"年末のごみ","最後の収集日"):"")
 +CC("/furusato",'<rect x="4" y="9" width="16" height="11" rx="1"/><path d="M3 9h18M12 9v11M12 9c-2-4-6-3-5 0M12 9c2-4 6-3 5 0"/>',"ふるさと納税",Y(901,1231)?"12/31まで":"返礼品くらべ")
 +CC("/kaitai",'<path d="M4 20h16M6 20V9h6v11M12 13h6v7M9 9V5h9"/>',"解体の補助","費用と補助金")+"</div>"
 +'<h3>家と土地</h3><div class="mg">'+CC("/ikura",'<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-5h4v5"/>',"家・実家の値段","売るといくら")
 +CC("/fudosan-list",'<path d="M4 18l6-6 4 4 6-8"/><path d="M15 8h5v5"/>',"土地の値段",J.towns?J.towns+"の街の相場":"街の相場")
 +CC("/jikka/",'<circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l2 2"/>',"空き家・相続","どうするか")+"</div>"
 +'<h3>そのほか</h3><div class="mg">'+CC("/tomari",'<path d="M3 18V8M3 14h18v4M21 14v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="11" r="2"/>',"泊まり","近くの宿")
 +CC("/about",'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',"このサイトについて","作り・出どころ")+"</div></div>";
 sheet(h);sh.classList.add("mnu");sh.scrollTop=0;var nv=$$(".nav a"),was=nv.filter(function(x){return x.classList.contains("on")});nv.forEach(function(x){x.classList.toggle("on",x.dataset.n==="menu")});
 var back=function(){nv.forEach(function(x){x.classList.toggle("on",was.indexOf(x)>=0)})};var x=$(".mx",sh);if(x)x.onclick=function(){sh.hidden=true;sh.classList.remove("mnu");back()};
 var ob=new MutationObserver(function(){if(sh.hidden||!sh.classList.contains("mnu")){back();ob.disconnect()}});ob.observe(sh,{attributes:true,attributeFilter:["hidden","class"]})}
try{fetch("/shin/menu.json",{cache:"no-cache"}).then(function(r){return r.ok?r.json():null}).then(function(j){MJ=j}).catch(function(){})}catch(e){}
/* 表紙のタブ（今日・今週末は中で切り替え） */
$$(".tab[data-tab]").forEach(function(t){if(t.getAttribute("href")!=="#")return;t.onclick=function(e){e.preventDefault();var k=t.dataset.tab;
 $$(".tab[role=tab]").forEach(function(x){var on=x===t;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});
 $$(".sec[data-tab]").forEach(function(s){s.hidden=s.dataset.tab!==k})}});
if(location.hash==="#q"&&sp)setTimeout(openQ,50);
draw();
})();
