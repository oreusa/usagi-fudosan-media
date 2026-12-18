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
 var h='<div class="mn m7"><div class="hd7"><div class="rg"><b class="on">'+(KAN?'関東':'関西')+'</b></div><button type="button" class="mx" aria-label="閉じる">'+X+'</button></div>'
 +'<a class="mq" href="/odekake#q"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#8a8a8a" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>行きたい所・お店・街の名前</a>'
 /* 12/19 5:00 owner「ホームはおでかけだけ・ほかはメニューで違う項目にしてページごと分けたら」：大きな4行（分野の色の絵48px・名前・答えの1語・›） */
 +(function(){var I=function(c,d){return'<i class="b4i" style="background:'+c+'"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+d+'</svg></i>'};
 var B=function(h,ic,t,s){return'<a class="b4" href="'+h+'">'+ic+'<b>'+t+'</b><small>'+(s||"")+'</small>'+A+'</a>'};
 return'<div class="b4s">'+B("/odekake",P.od?'<i class="b4i"><img src="'+P.od+'" alt="" width="48" height="48" loading="lazy" decoding="async" onerror="this.remove()"></i>':I("#2f6b4f",'<path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>'),"おでかけ",J.now?J.now+"件":"")
 +B("/kaiten",I("#b4532a",'<path d="M4 10h16l-1.5-5h-13z"/><path d="M5 10v10h14V10M10 20v-5h4v5"/>'),"開店・閉店",J.kaiten_2w!=null?"2週間で"+J.kaiten_2w+"件":"")
 +B("/okaimono",I("#9a6b0c",'<path d="M6 7h12l-1 13H7z"/><path d="M9 7a3 3 0 0 1 6 0"/>'),"おかいもの",J.okaimono?J.okaimono+"品":"")
 +B("/fudosan-list",I("#2b4c7e",'<path d="M3 21h18M5 21V10l7-5 7 5v11"/><path d="M9 21v-6h6v6"/>'),"家と土地",J.towns?J.towns+"の街":"")+'</div>'})()
 +'<div class="dy"><a href="/odekake?c=today"><b>今日</b></a><a href="/odekake?c=tom"><b>明日</b></a><a href="/odekake?c=we"><b>今週末</b> '+sat.getDate()+"・"+sun.getDate()+'</a><a href="/odekake?c=end"><b>終了間近</b></a></div>';
 /* 12/18 21:20 owner「ちゃんとジャンル分けないと意味わかんない」→ 段を「ジャンル」「お店・買い物」「家と土地」に分け、ジャンルは色の点と件数（menu.json "g"＝/odekake の段と同じ数） */
 var G=J.g||{},GN=function(k){return G[k]?G[k]+"件":""},D=function(c){return'<i class="gd" style="background:'+c+'"></i>'};
 var RG=function(h,c,t,s){return'<a href="'+h+'">'+D(c)+"<b>"+t+"</b>"+(s?"<small>"+s+"</small>":"")+"</a>"};
 var GS=function(){var n=0;for(var i=0;i<arguments.length;i++)n+=G[arguments[i]]||0;return n?n+"件":""};
 var S=[];S.push(RG("/odekake?g=art","#4c6ef5","アート・展示",GS("art")));if(Y(1101,228))S.push(RG("/odekake?g=light","#c08a12","光・イルミ",GS("light")||(J.light?J.light+"か所":"")));
 if(Y(1101,1225))S.push(RG("/christmas","#c0392b","クリスマス","12/25まで"));
 S.push(RG("/odekake?g=spot,flower,koyo","#2f8f7a","名所・おでかけ",GS("spot","flower","koyo")));S.push(RG("/odekake?g=play,animal","#2f9e6b","遊ぶ・動物",GS("play","animal")));
 S.push(RG("/odekake?g=quest,fes","#d9603b","体験・祭り",GS("quest","fes")));S.push(RG("/odekake?c=we,free","#7fa98a","今週末・無料",J.we_free?J.we_free+"件":""));
 var M=[];M.push(R("/kaiten","新しい店",J.kaiten_2w!=null?"2週間で "+J.kaiten_2w+"件":J.kaiten_week!=null?"今週 "+J.kaiten_week+"件":""));if(ME)M.push(R("/kaiten?q="+encodeURIComponent(ME),ME+"の店",""));
 if(Y(1201,110))M.push(R("/hatsuuri","初売り・福袋","1/1から"));M.push(R("/okaimono","日用品の値段",J.okaimono?J.okaimono+"品":""));
 h+='<div class="sc7"><p class="ey">おでかけのジャンル</p><div class="li g7">'+S.join("")+"</div></div>"
 +'<div class="fo"><a href="/ikura">実家を売る</a><a href="/kaitai">解体の補助</a><a href="/tomari">泊まり</a><a href="/furusato">ふるさと納税</a><a href="/about">このサイトについて</a></div></div>';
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
