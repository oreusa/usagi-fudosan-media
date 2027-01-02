var TNK={ka:new RegExp("^/(okaimono|nesage|otoku|furusato|kau|kaimawari|tanka|hatsuuri|cake|present)"),od:new RegExp("^/(o\\/|odekake|illumination|koyo|ima|tomari|hatsumode|christmas|toshikoshi|kawaru|setsubun|ebisu|ume|ichigo|hina|tondo|dezome|tenrankai|yuki|valentine|tokubetsu)"),ie:new RegExp("^/(nenmatsu|machi|jikka|kaitai|chika|uru|ikura|moushikomi|gyosha|sagasu|shindan|akiya|fudosan|koe|ranking|townnotes|ie\\b)")};/*KBN 自動：kbn.json から。手で直さない*/
/* 新しいHP（11/19）の共通の土台：空（昼の日差し・夜の星）・頭（ロゴ・昼夜）・下のバー・MENU・下から出る板・数え上がり。
   どのページも同じ物を読む。ページの中身は各ページの JS（odekake.js・ie.js …）が #main に作る。
   決まり：普通の役目＋こだわり1つ。動かすのは transform と opacity だけ。 */
/* 11/27 近未来の見本 ?mihon=3（この端末で覚える・?mihon=0 で外す）→ mirai.js。カードが開く動きは来たページの最初の絵より前に決める必要があるので、ここで先に入れる */
try{(function(){var q=location.search.match(/[?&]mihon=([03])\b/);if(q)q[1]==="3"?localStorage.setItem("tn_mirai","1"):localStorage.removeItem("tn_mirai");if(localStorage.getItem("tn_mirai")!=="1"||window.__mrl)return;window.__mrl=1;var D=document,st=D.createElement("style");st.textContent="@view-transition{navigation:auto}::view-transition-group(*){animation-duration:.42s;animation-timing-function:cubic-bezier(.2,.8,.2,1)}::view-transition-old(root){animation:mr-out .28s ease both}::view-transition-new(root){animation:mr-in .36s cubic-bezier(.2,.8,.2,1) both}::view-transition-old(mrhero),::view-transition-new(mrhero){height:100%;object-fit:cover}@keyframes mr-out{to{opacity:0;transform:scale(.985)}}@keyframes mr-in{from{opacity:0;transform:translateY(10px)}}@media (prefers-reduced-motion:reduce){::view-transition-group(*),::view-transition-old(*),::view-transition-new(*){animation:none!important}}";D.head.appendChild(st);addEventListener("pagereveal",function(e){var s="";try{s=sessionStorage.getItem("mr_vt")||"";sessionStorage.removeItem("mr_vt")}catch(x){}if(!e.viewTransition||!s)return;var t=s.split("/").pop().split("?")[0],x=D.querySelectorAll("img"),h=null,i;for(i=0;i<x.length;i++)if(t&&(x[i].currentSrc||x[i].getAttribute("src")||"").indexOf(t)>=0){h=x[i];break}if(!h)for(i=0;i<x.length;i++)if(x[i].getAttribute("fetchpriority")==="high"){h=x[i];break}if(h){h.style.viewTransitionName="mrhero";e.viewTransition.finished.then(function(){h.style.viewTransitionName=""})}});var m=D.createElement("script");m.src="/shin/mirai.js?v=2";m.defer=true;D.head.appendChild(m)})()}catch(e){}
/* 12/1 owner「4分野ごっちゃ・戻り方が分からない・幻想的に」→ 見本 ?mihon=4（この端末で覚える・?mihon=0 で外す）→ sora.js：4冊のノートの空と色・いまここ・バーにホーム */
/* 12/1 23:45 owner「本番は？」→ 季節の空を全員のふだんの形に（tn_sora2・"0" の時だけ外す）。?mihon=0 で前の形・?mihon=4 で戻す */
try{(function(){var q=location.search.match(/[?&]mihon=([04])\b/),v=null;try{if(q)localStorage.setItem("tn_sora2",q[1]==="4"?"1":"0");v=localStorage.getItem("tn_sora2")}catch(e){}if(v==="0"||window.__sorl)return;window.__sorl=1;/* 12/9 owner「HPまた変なの一瞬写ったり」：shin.js の前の形→look.css→sora.js の扉 と3回描き変わるのが見えていた → できあがるまで中身を伏せ、1回だけふわっと出す（2.2秒で必ず出す） */var _H=document.documentElement,_t0=Date.now();_H.classList.add("sowt");var _st=document.createElement("style");_st.textContent="html.sowt body>*:not(#sky):not(#sora){opacity:0!important}html.sorv body>*:not(#sky):not(#sora){transition:none}";document.head.appendChild(_st);window.__sorv=function(){if(!_H.classList.contains("sowt"))return;var l=document.querySelector('link[href*="/shin/look.css"]');var j=document.querySelector('script[src*="/shin/look.js"]');if(((l&&!l.sheet)||(j&&(!window.__lkr||(window.__lkp&&document.querySelector(".h1t"))))||(window.__k6w&&Date.now()-_t0<1500))&&Date.now()-_t0<1800)return setTimeout(window.__sorv,40);_H.classList.add("sorv");_H.classList.remove("sowt")};setTimeout(function(){_H.classList.remove("sowt")},2200);/* 12/19 ホームは sora.js が組むまで骨組みを出す。読めない時だけ15秒で前の表紙（c3）を出す */setTimeout(function(){if(!_H.classList.contains("sotop"))_H.classList.add("sofb")},30000);/* 12/6 全部押す点検：「‹ ホーム｜家と土地」の帯が後から入り、PCで画面が40pxずれていた（CLS）→ 入る場所を先に空けておく */try{var _p=location.pathname.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,"");if(TNK.ka.test(_p)||TNK.od.test(_p)||/^\/kaiten/.test(_p)||TNK.ie.test(_p))document.documentElement.classList.add("sow")}catch(e){}var s=document.createElement("script");s.src="/shin/sora.js?v=72";s.onerror=function(){_H.classList.add("sofb")};document.head.appendChild(s)})()}catch(e){}
(function(){
"use strict";
/* 11/20 19:20 見た目の見本 ?look=a|b|c（この端末で覚える・?look=0 で外す）→ look.css・look.js */
try{if(localStorage.getItem("tn_ty2")!=="0"&&!/[?&]ty=0/.test(location.search))document.documentElement.classList.add("lk-t1")}catch(e){}try{var _lk=location.search.match(/[?&]look=([abcdef0])/);if(_lk)localStorage.setItem("tn_lk2",_lk[1]);var _lv=localStorage.getItem("tn_lk2")||"f";if(_lv&&_lv!=="0"&&!document.getElementById("lkcss")){document.documentElement.classList.add("lk","lk-"+_lv);if(_lv==="d"||_lv==="e"||_lv==="f")document.documentElement.classList.add("lk-a","lk-d");if(_lv==="f")document.documentElement.classList.add("lk-e");var _l=document.createElement("link");_l.rel="stylesheet";_l.href="/shin/look.css?v=46";document.head.appendChild(_l);var _s=document.createElement("script");_s.src="/shin/look.js?v=42";_s.defer=true;document.head.appendChild(_s)}}catch(e){}
var H=document.documentElement,app=document.getElementById("app");
/* 11/20 owner「いいと思う」：分野ごとの色の線（iro）をふだんの見た目に。?iro=0 で外せる（この端末で覚える） */
try{var _q=location.search.match(/[?&]iro=([01])/);if(_q)localStorage.setItem("tn_iro",_q[1]);if(localStorage.getItem("tn_iro")!=="0"){var _p=location.pathname,_n=_p.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,""),_f=/^\/(shin\/cover\d?)?$|^\/index/.test(_p)?"top":/kaiten/.test(_p)?"kai":(TNK.ka.test(_n)||/okaimono|furusato|nesage|otoku|tanka|kaimawari|shin\/kau/.test(_p))?"kau":(TNK.ie.test(_n)||/fudosan|ikura|uru|ranking|machi|jikka|chika|akiya|kaitai|sagasu|moushikomi|gyosha|koe|shin\/ie/.test(_p))?"ie":"od";document.documentElement.classList.add("iro");document.documentElement.setAttribute("data-f",_f)}}catch(e){}
var CFG=JSON.parse(document.getElementById("cfg").textContent);
/* 11/20 owner「不動産・実家・空き家 ごっちゃになる・バラバラすぎる 整理して」：家と土地のページを3つの目的に分ける。
   上＝3つの目的の切りかえ（街の相場／売る・買う／実家・空き家）、下のバー＝今の目的のページだけ、MENU＝3つの見出しで全部。
   関西・関東とも同じ物（関東に無いページ＝まちランキング は出さない。相談は 11/10 から関東も同じ）。
   11/20 17:14 owner「月に任せる・他社と比べて勝つ」→ ふだんの見た目に（?seiri=0 でこの端末だけ前の形）。 */
function ieOrg(P,kt){
  var on=false;try{var q=location.search.match(/[?&]seiri=([01])/);if(q)localStorage.setItem("tn_seiri",q[1]);on=localStorage.getItem("tn_seiri")!=="0"}catch(e){}
  if(!on)return null;
  var p=P.replace(/\.html$/,"").replace(/\/index$/,"/");
  if(!/^\/(fudosan-list|machi\/|chika-|ranking|uru|ikura|sagasu|moushikomi|gyosha|fudosan$|jikka|kaitai|akiya|shindan)/.test(p))return null;
  var I={find:'<path d="M3 21h18M5 21V9l7-5 7 5v12"/><path d="M9.5 21v-6h5v6"/>',
   rank:'<path d="M5 20V11M12 20V5M19 20v-6"/>',pin:'<path d="M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/>',star:'<path d="M12 4l2.4 5 5.4.6-4 3.7 1.1 5.3L12 16l-4.9 2.6 1.1-5.3-4-3.7 5.4-.6z"/>',
   sell:'<path d="M3 12l9-8 9 8"/><path d="M6 10v10h12V10"/><path d="M10 15h4"/>',
   tag:'<path d="M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.6 8.6a1.2 1.2 0 0 1 0 1.7l-7 7a1.2 1.2 0 0 1-1.7 0z"/><circle cx="8" cy="8" r="1.6"/>',
   key:'<circle cx="8" cy="15" r="4.2"/><path d="M11 12l8.5-8.5M16.5 6.5l2.5 2.5M14 9l2 2"/>',
   chat:'<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',
   note:'<path d="M6 3.5h10l3 3V20.5H6z"/><path d="M9 10h7M9 13.5h7M9 17h4"/>',
   check:'<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 12.5l2.7 2.7L16.5 9"/>',
   calc:'<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8 7.5h8M8.5 12h0M12 12h0M15.5 12h0M8.5 16h0M12 16h0M15.5 16h0"/>',
   gift:'<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3 9h18M12 9v11M12 9c-1.5-3-5-4-5-1.5S10 9 12 9zm0 0c1.5-3 5-4 5-1.5S14 9 12 9z"/>',
   box:'<path d="M3.5 8l8.5-4 8.5 4v9l-8.5 4-8.5-4z"/><path d="M3.5 8l8.5 4 8.5-4M12 12v9"/>',
   home:'<path d="M4 11l8-6 8 6v9H4z"/><path d="M9 20v-4.5h6V20"/><path d="M15.5 6.5V4h2v4"/>'};
  /* 17:27 owner「こんな項目いっぱいいるかな？一緒に出来るやつもある」→ 13を7つに（18:28 owner「片付けだけの反響あるかも」→ 片付けを名前に出し、片付けだけの見積りを足して8つ）。ページの中から行ける物（近くの街＝街をさがすのボタン・
     売る前に＝いくら？の中・診断と空き家の多い街＝実家・空き家の中・補助金ランキング＝解体の中）は並べない。まちランキング（駅・人口）は家と土地の並びから外す（ページの下のバーは同じ4つ）。 */
  var G=[{t:"街の相場",i:[["街の値段と地価","街をさがす","find","/fudosan-list"],["地価ランキング","地価","rank",kt?"/chika-kanto":"/chika-kansai"]]},
   {t:"売る・買う",i:[["いくらで売れる？","いくら？","tag","/ikura"],["家を買いたい","買いたい","key","/sagasu"],["無料の相談","相談する","chat","/moushikomi"]]},
   {t:"実家・空き家",i:[["実家・空き家","実家・空き家","note","/jikka/"],["片付け・解体の費用と補助金","解体","calc","/kaitai"],["片付け・遺品整理の無料見積り","片付け","box","/moushikomi?want=%E7%89%87%E4%BB%98%E3%81%91%E3%83%BB%E9%81%BA%E5%93%81%E6%95%B4%E7%90%86%E3%81%AE%E8%A6%8B%E7%A9%8D%E3%82%8A"]]}];
  var want="";try{want=new URLSearchParams(location.search).get("want")||""}catch(e){}
  var g=/^\/(jikka|kaitai|akiya|shindan)/.test(p)||(/^\/moushikomi/.test(p)&&/片付|解体|実家|空き家/.test(want))?2:/^\/(uru|ikura|sagasu|moushikomi|gyosha|fudosan$)/.test(p)?1:0;
  var cu=/^\/(jikka|shindan|akiya)/.test(p)?"/jikka/":/^\/machi\//.test(p)?"/fudosan-list":/^\/kaitai/.test(p)?"/kaitai":/^\/chika-/.test(p)?(kt?"/chika-kanto":"/chika-kansai"):/^\/uru/.test(p)?"/ikura":p;
  var svg=function(k){return '<svg viewBox="0 0 24 24">'+I[k]+'</svg>'};
  /* 11/20 17:25 owner「めっちゃ使いにくい」「何をするにもたどり着くには経由がいる」：上の切りかえと、目的ごとに変わる下のバーで
     行き先が2重・どこでも違う形だった → 上の切りかえは消す。下のバーはどの家と土地のページでも同じ4つ（よく使う行き先へ1回）。
     そのほかは入口（/fudosan-list）に全部並べる＋MENU。 */
  var ja=cu==="/jikka/"||cu==="/kaitai";
  var bi=[["街をさがす","find","/fudosan-list",cu==="/fudosan-list"],["いくら？","tag","/ikura",cu==="/ikura"],["実家・空き家","note","/jikka/",ja],["相談する","chat","/moushikomi",cu==="/moushikomi"&&!ja]];
  var nav=bi.map(function(x){return {t:x[0],ic:x[1],svg:svg(x[1]),href:x[2],cur:x[3]}});
  var menu=[];G.forEach(function(x){x.i.forEach(function(y){menu.push([y[0],y[3]].concat(y[3]===cu?[1]:[]))})});
  return {g:g,seg:"",nav:nav,menu:menu,G:G};
}
/* MENU の並び：["#","見出し"] は見出しの行（番号は数えない） */
function muList(items){var n=0;return items.map(function(m){if(m[1]==="#")return '<li class="mg">'+m[0]+'</li>';n++;return '<li><a href="'+m[1]+'"'+(m[2]?' class="here"':'')+' style="transition-delay:'+(60+n*30)+'ms"><small>'+(n<10?'0':'')+n+'</small>'+m[0]+'</a></li>'}).join("")}
var IEO=ieOrg(location.pathname,(CFG.reg&&CFG.reg.n==="関東")||/kanto|lifenote|life-note|usagi-life/.test(location.hostname));
if(IEO){var _fa=(CFG.nav||[]).filter(function(n){return n.a==="find"})[0];CFG.nav=IEO.nav.map(function(n){return _fa&&n.href==="/fudosan-list"&&n.cur?{t:n.t,svg:n.svg,a:"find",cur:1}:_fa&&n.href==="/fudosan-list?geo=1"?{t:n.t,svg:n.svg,a:"geo"}:n});CFG.menu.items=IEO.menu;window.TN_IEG=IEO.G;document.documentElement.classList.add("ieo")}
/* 11/21 owner まわりの声「何を触ったらいいか分からない」「MENUを押すと先にもっと枝分かれ」→ 見本 ?kn=1（?kn=0 で前）：
   下のバーはどのページでも同じ4つの部屋（おでかけ・家と土地・おかいもの・開店閉店）。今いる部屋に印。MENU は今の部屋のページだけ（ほかの部屋はバーにある）。 */
var KN=0;try{var _kq=location.search.match(/[?&]kn=([01])/);if(_kq)localStorage.setItem("tn_kn2",_kq[1]);KN=localStorage.getItem("tn_kn2")!=="0"}catch(e){}
if(KN){document.documentElement.classList.add("lk-kn");
  var _kp=location.pathname.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,"");
  var _rm=TNK.ka.test(_kp)?2:TNK.od.test(_kp)?0:/^\/kaiten/.test(_kp)?3:TNK.ie.test(_kp)?1:-1;
  CFG.nav=[["おでかけ","map","/odekake"],["家と土地","inn","/fudosan-list"],["おかいもの","yen","/okaimono"],["開店閉店","buy","/kaiten"]].map(function(x,i){return {t:x[0],ic:x[1],href:x[2],cur:i===_rm}});
  if(CFG.menu)CFG.menu.rel=[["トップへ","/"]]}
/* 11/22 owner「snsとかどこにあるの？」→ MENU の一番下に Instagram・Threads・X（見本 kn） */
var _K2=/kanto|lifenote|life-note|usagi-life/.test(location.hostname),_SN=_K2?[["Instagram","https://www.instagram.com/usagichan_ai_si/"],["Threads","https://www.threads.com/@usagichan_ai_si"],["X","https://x.com/ai_usagichan"]]:[["Instagram","https://www.instagram.com/fudousan_ai_si/"],["Threads","https://www.threads.com/@fudousan_ai_si"],["X","https://x.com/fudosan_ai_si"]],
 _SI={Instagram:'<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9" fill="currentColor" stroke="none"/>',Threads:'<path d="M16.6 11.3c2.2.9 3.2 2.7 2.6 4.8-.8 2.9-3.9 4.4-7.1 4.2-4.3-.3-7-3.3-7-8.3s2.8-8.1 7.2-8.3c3.5-.1 6 1.6 7 4.7"/><path d="M16.6 11.3c-.4 3.4-2.3 4.8-4.5 4.7-1.7-.1-2.9-1.1-2.8-2.6.1-1.7 1.8-2.6 4.1-2.5 1.1 0 2.2.2 3.2.4"/>',X:'<path d="M4 4l16 16M20 4L4 20"/>'},
 _SNH='<div class="mnsn">'+_SN.map(function(x){return '<a href="'+x[1]+'" target="_blank" rel="noopener">'+x[0]+'</a>'}).join("")+'</div>';

/* 11/19 関東も同じ土台で作る：地域の違い（名前・府県・色・地図・ロゴ）は CFG.reg。無ければ関西 */
var REG=CFG.reg||{n:"関西",brand:"TOWN NOTE",logo:"/assets/logo-s.png?v=2",logon:"/assets/logo-s-night.png",pref:["大阪","京都","兵庫","奈良","滋賀","和歌山"],pfs:"大阪・京都・兵庫・奈良・滋賀・和歌山",pc:{"大阪":"#D9775A","京都":"#9C7BB8","兵庫":"#4F86C6","奈良":"#5FA06A","滋賀":"#3FA3B5","和歌山":"#E09A3E"},fl:{"大阪":"#F7D9CC","京都":"#E6DBF1","兵庫":"#D6E4F5","奈良":"#D8ECD4","滋賀":"#D0EBEF","和歌山":"#F8E4C4"},lb:{"兵庫":[62,105],"京都":[122,78],"滋賀":[176,92],"大阪":[118,165],"奈良":[156,178],"和歌山":[118,215]},sl:{"大阪":"osaka","京都":"kyoto","兵庫":"hyogo","奈良":"nara","滋賀":"shiga","和歌山":"wakayama"},vb:"10 15 200 250"};
var RM=matchMedia("(prefers-reduced-motion:reduce)").matches;
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
function el(h){var t=document.createElement("template");t.innerHTML=h.trim();return t.content.firstChild}
function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
var now=new Date(Date.now()+9*36e5),TD=now.toISOString().slice(0,10),seed=+TD.replace(/-/g,"");
var WD="日月火水木金土";
function dd(s){return new Date(s+"T00:00:00Z")}
function diff(a,b){return Math.round((dd(b)-dd(a))/864e5)}
/* 11/24 休館日（tools/kyukan.py と同じ決まり）。夜の見回り：11/23（月・祝）の翌日、月曜休館の館が振替で休みなのに「開催中」だった。
   dy="wd:曜日の数字(0=日)＋h"（h＝祝日は開く・その次の平日は休み）か「開く日の並び」・cl="-休む日,+開く日"。休みなら理由の文 */
var HOL={"2026-11-03":1,"2026-11-23":1,"2027-01-01":1,"2027-01-11":1,"2027-02-11":1,"2027-02-23":1,"2027-03-21":1,"2027-03-22":1,"2027-04-29":1,"2027-05-03":1,"2027-05-04":1,"2027-05-05":1,"2027-07-19":1,"2027-08-11":1,"2027-09-20":1,"2027-09-23":1,"2027-10-11":1,"2027-11-03":1,"2027-11-23":1,"2028-01-01":1,"2028-01-10":1};
function shut(x,t){t=t||TD;var cl=(x.cl||"").split(","),dy=x.dy||"";if(cl.indexOf("+"+t)>=0)return "";if(cl.indexOf("-"+t)>=0)return "休みの日";
  if(/^\d{4}-\d\d-\d\d(,\d{4}-\d\d-\d\d)*$/.test(dy))return dy.split(",").indexOf(t)>=0?"":"休みの日";
  var m=/^wd:(\d+)(h?)$/.exec(dy);if(!m)return "";if(m[2]&&HOL[t])return "";var D0=dd(t),w=D0.getUTCDay();if(m[1].indexOf(String(w))<0)return "休館日";
  if(m[2]){var p=new Date(D0.getTime()-864e5);while(HOL[p.toISOString().slice(0,10)]){if(m[1].indexOf(String(p.getUTCDay()))<0)return "祝日の翌日で休館";p=new Date(p.getTime()-864e5)}}
  return ""}

function md(s){var d=dd(s);return (d.getUTCMonth()+1)+"/"+d.getUTCDate()+"（"+WD[d.getUTCDay()]+"）"}
var IC={sun:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/></svg>',
 moon:'<svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>',
 now:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
 we:'<svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/></svg>',
 map:'<svg viewBox="0 0 24 24"><path d="M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/></svg>',
 inn:'<svg viewBox="0 0 24 24"><path d="M4 11l8-6 8 6v9H4z"/><path d="M10 20v-5h4v5"/></svg>',
 find:'<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg>',
 rank:'<svg viewBox="0 0 24 24"><path d="M5 20V11M12 20V5M19 20v-6"/></svg>',
 sell:'<svg viewBox="0 0 24 24"><path d="M3 12l9-8 9 8"/><path d="M6 10v10h12V10"/><path d="M10 15h4"/></svg>',
 buy:'<svg viewBox="0 0 24 24"><path d="M4 7h16l-1.5 11.5a2 2 0 0 1-2 1.5H7.5a2 2 0 0 1-2-1.5z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>',
 yen:'<svg viewBox="0 0 24 24"><path d="M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.6 8.6a1.2 1.2 0 0 1 0 1.7l-7 7a1.2 1.2 0 0 1-1.7 0z"/><circle cx="8" cy="8" r="1.6"/></svg>',
 down:'<svg viewBox="0 0 24 24"><path d="M4 6l6 6 4-4 6 7"/><path d="M15 15h5v-5"/></svg>',
 star:'<svg viewBox="0 0 24 24"><path d="M12 4l2.4 5 5.4.6-4 3.7 1.1 5.3L12 16l-4.9 2.6 1.1-5.3-4-3.7 5.4-.6z"/></svg>',
 gift:'<svg viewBox="0 0 24 24"><rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3 9h18M12 9v11M12 9c-1.5-3-5-4-5-1.5S10 9 12 9zm0 0c1.5-3 5-4 5-1.5S14 9 12 9z"/></svg>'};

/* ---- 骨組み ---- */
app.innerHTML='<div class="wrap"><header class="top"><a class="brand" href="/" aria-label="トップへ"><img id="logo" src="'+REG.logo+'" alt="'+REG.brand+'"><b>'+REG.brand+'</b></a>'+
 '<button class="tg" id="tg" role="switch" aria-checked="false" aria-label="夜の画面にする"><i class="kn"></i><span class="su"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path class="sp" d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/></svg></span><span class="mo"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg></span></button></header>'+(IEO?IEO.seg:'')+'</div>'+
 '<main id="main"></main>'+
 '<div class="wrap"><footer class="ft">'+(CFG.foot||"")+'<br><a href="/">'+REG.brand+' トップ</a>　<a href="/privacy">プライバシー</a>　<a href="mailto:townnote.app@gmail.com">お問い合わせ</a></footer></div>'+
 '<nav class="nav" id="nav" aria-label="すぐ移動">'+CFG.nav.map(function(n,i){return n.href?'<a href="'+n.href+'"'+(n.cur?' class="cur" aria-current="page"':'')+'>'+(n.svg||IC[n.ic])+'<span>'+n.t+'</span></a>':'<button data-a="'+n.a+'"'+(i===0||n.cur?' class="cur" aria-current="page"':'')+'>'+(n.svg||IC[n.ic])+'<span>'+n.t+'</span></button>'}).join("")+'<button class="mn" id="mnb" aria-label="メニュー"><em></em><span>MENU</span></button></nav>'+
 '<div class="sh" id="sh" aria-hidden="true"><div class="bk"></div><div class="pn" role="dialog" aria-modal="true"><div class="grab"><i></i></div><button class="shr" aria-label="友だちに送る"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></button><button class="x" aria-label="閉じる">×</button><div id="shc"></div></div></div>'+
 '<div class="mu" id="mu"><div class="bk"></div><div class="pn"><div class="k">'+CFG.menu.k+'</div><ol>'+
 muList(CFG.menu.items)+
 '</ol><div class="rel">'+CFG.menu.rel.map(function(r){return '<a href="'+r[1]+'">'+r[0]+'</a>'}).join("")+'</div>'+(document.documentElement.classList.contains("lk-kn")?_SNH:'')+'</div></div>';

/* 数え上がり（data-n。小数は data-d で桁、data-f で 1,234 の形） */
function fmt(v,b){var d=+(b.dataset.d||0),s=d?v.toFixed(d):String(Math.round(v));if(b.dataset.f)s=s.replace(/\B(?=(\d{3})+(?!\d))/g,",");return (b.dataset.pre||"")+s}
/* 12/9 owner「変なの一瞬写る」：開くたびに 69→89→112 と数字が変わって見えた → 数え上がりはやめ、最初から本当の数だけ */function countUp(b){var n=+b.dataset.n;b.textContent=fmt(n,b);return;var t0=performance.now();if(RM||!isFinite(n)){b.textContent=fmt(n,b);return}
  (function f(t){var k=Math.min(1,(t-t0)/700),e=1-Math.pow(1-k,3);b.textContent=fmt(n*(.6+.4*e),b);if(k<1)requestAnimationFrame(f)})(t0)}
var cio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){cio.unobserve(e.target);countUp(e.target)}})},{rootMargin:"0px"});
/* 11/19 owner「動作悪い」：0円・0件が見えないように、最初から本当の数を出し、見えた時に6割から少しだけ上がる */
function counts(root){$$("[data-n]",root).forEach(function(b){b.textContent=fmt(+b.dataset.n,b);cio.observe(b)})}
/* 見えたら伸びる棒（data-w＝0〜1） */
var bio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){bio.unobserve(e.target);e.target.style.transform="scaleX("+e.target.dataset.w+")"}})});
function bars(root){$$("[data-w]",root).forEach(function(b){if(RM)b.style.transform="scaleX("+b.dataset.w+")";else bio.observe(b)})}

/* 11/20 ページの下の一覧（HTML のまま・検索用にも）を、足（.ft）の上へ */
(function(){var ft=app.querySelector(".ft");if(ft)[].forEach.call(document.querySelectorAll("body>.ix"),function(ix){ft.parentNode.insertBefore(ix,ft)})})(); /* 12/15 footer.design で点検：ページ一覧が足の下に離れて出ていた→全部 足の上へ */
/* ---- 下から出る板 ---- */
/* 11/20 #app の中だと上の題の帯（#tb）が板より上に来て、MENU や板の上の方を押すと後ろが動いた → 板は body の直下へ */
["#sh","#mu"].forEach(function(q){var e=$(q);if(e)document.body.appendChild(e)});
var sh=$("#sh"),shc=$("#shc"),shOpen=false;
var shFrom=null;function sheet(html,from,after){shFrom=from||null;var go2=function(){shc.innerHTML=html;$(".pn",sh).scrollTop=0;sh.classList.add("op");sh.setAttribute("aria-hidden","false");document.body.style.overflow="hidden";counts(shc);bars(shc);if(after)after(shc)};
  if(!shOpen)history.pushState({sh:1},"");shOpen=true;
  if(from&&document.startViewTransition&&!RM&&!document.hidden){/* 12/20 手本D：画面が隠れている時は移りを使わない・失敗は受け止める */from.style.viewTransitionName="ph";sh.classList.add("nov");
    var t=document.startViewTransition(function(){from.style.viewTransitionName="";go2();var p=$(".pim",shc);if(p)p.style.viewTransitionName="ph"});
    var _fz=function(){var p=$(".pim",shc);if(p)p.style.viewTransitionName="";sh.classList.remove("nov")};t.ready.catch(function(){});t.updateCallbackDone&&t.updateCallbackDone.catch(function(){});t.finished.then(_fz,_fz)}
  else go2()}
function closeSheet(back){if(!shOpen)return;shOpen=false;sh.classList.remove("op");sh.setAttribute("aria-hidden","true");document.body.style.overflow="";if(back!==false&&history.state&&history.state.sh)history.back()}
addEventListener("popstate",function(){if(shOpen)closeSheet(false)});
$(".bk",sh).onclick=function(){closeSheet()};$(".x",sh).onclick=function(){closeSheet()};
shc.addEventListener("click",function(e){if(e.target.closest("[data-share]")){try{navigator.share({title:document.title,url:location.href})}catch(_){}}});
/* 11/22 owner「送るボタンもなくなったけどいらない？」→ いる。開いた1件をいつでも送れるように、閉じるの横に送る（スマホの共有。無い時はリンクを写す） */
function tnShare(t,u){try{if(navigator.share){navigator.share({title:t,url:u});return}}catch(_){}try{navigator.clipboard.writeText(u);var m=document.createElement("div");m.className="tncp";m.textContent="リンクを写しました";document.body.appendChild(m);setTimeout(function(){m.remove()},1800)}catch(_){}}
window.TN_SHARE=tnShare;
var _shr=$(".shr",sh);if(_shr)_shr.addEventListener("click",function(){var a=$('a[href^="/o/"],a[href^="/kaiten/"]',shc),h=$("h2,h3,b",shc);tnShare((h?h.textContent.trim()+"｜":"")+document.title,a?new URL(a.getAttribute("href"),location.href).href:location.href)});
/* 12/20 手本O②：下へ引くと閉じる（前から）＋左右に引くと隣の催しへ（一覧のカードから開いた時だけ） */
(function(){var pn=$(".pn",sh),y0=null,x0=0,dy=0,dx=0,ax="";
 function nb(d){var c=shFrom&&shFrom.closest&&shFrom.closest("[data-i]");if(!c||!c.parentNode||!document.body.contains(c))return null;var L=[].filter.call(c.parentNode.children,function(e){return e.hasAttribute("data-i")&&e.offsetParent!==null});var i=L.indexOf(c);return i<0?null:L[i+d]||null}
 function hs(t){for(var e=t;e&&e!==pn;e=e.parentNode){if(e.scrollWidth>e.clientWidth+2&&/auto|scroll/.test(getComputedStyle(e).overflowX))return 1}return 0}
 pn.addEventListener("touchstart",function(e){var t=e.touches[0];x0=t.clientX;y0=t.clientY;dy=dx=0;ax=hs(e.target)?"n":""},{passive:true});
 pn.addEventListener("touchmove",function(e){if(y0==null||ax==="n")return;var t=e.touches[0];dy=t.clientY-y0;dx=t.clientX-x0;
  if(!ax&&(Math.abs(dx)>10||Math.abs(dy)>10))ax=Math.abs(dx)>Math.abs(dy)*1.4&&nb(dx<0?1:-1)?"x":(dy>0&&pn.scrollTop<=0?"y":"n");
  if(ax==="y"&&dy>0){pn.style.transition="none";pn.style.transform="translate3d(0,"+dy+"px,0)"}
  else if(ax==="x"){pn.style.transition="none";pn.style.transform="translate3d("+dx*.6+"px,0,0)";pn.style.opacity=1-Math.min(.5,Math.abs(dx)/600)}},{passive:true});
 pn.addEventListener("touchend",function(){if(y0==null)return;var a=ax;y0=null;ax="";pn.style.transition="";pn.style.transform="";pn.style.opacity="";
  if(a==="y"&&dy>110)closeSheet();else if(a==="x"&&Math.abs(dx)>70){var n=nb(dx<0?1:-1);if(n){try{n.scrollIntoView({block:"nearest"})}catch(_){}n.click()}}},{passive:true})})();

/* ---- 下のバー ---- */
var nav=$("#nav"),ly=scrollY,navFn=null;
nav.addEventListener("pointerdown",function(e){var b=e.target.closest("a,button");if(!b)return;var r=b.getBoundingClientRect(),s=document.createElement("i");s.className="rp";s.style.left=(e.clientX-r.left)+"px";s.style.top=(e.clientY-r.top)+"px";b.appendChild(s);setTimeout(function(){s.remove()},650);
  b.classList.remove("tap");void b.offsetWidth;b.classList.add("tap")});
nav.addEventListener("click",function(e){var c=e.target.closest("a.cur");if(c&&c.pathname===location.pathname){e.preventDefault();scrollTo({top:0,behavior:RM?"auto":"smooth"});return}var b=e.target.closest("[data-a]");if(!b||!navFn)return;navFn(b.dataset.a)});
function navCur(a){$$("#nav [data-a]").forEach(function(b){b.classList.toggle("cur",b.dataset.a===a)})}
/* 11/19 下へ流す間だけ隠し、指を止めたら（0.8秒）すぐ戻す。押した後に勝手に動いた時もバーが消えたままにならない */
var nvT;/* 12/20 手本Q：メニューはもう沈めないので、スクロールのたびに動く処理は外した */
/* 11/20 子のページ（1件・府県・ランキングなど）は親の行に印 */(function(){if(document.querySelector(".mu li a.here"))return;var P0=location.pathname.replace(/\.html$/,""),b=null,bl=0;Array.prototype.forEach.call(document.querySelectorAll(".mu li a"),function(a){var u=a.getAttribute("href");if(!u||u.charAt(0)!=="/"||u==="/")return;var v=u.replace(/\/$/,"");if(P0.indexOf(v)===0&&v.length>bl){b=a;bl=v.length}});if(!b&&/^\/o\//.test(P0))b=document.querySelector('.mu li a[href="/odekake"]');if(b)b.classList.add("here")})();/* 11/20 owner「メニューを触ろうとすると後ろが反応する」：開いている間は後ろのページを動かさない */var mu=$("#mu"),mo=function(o){var was=mu.classList.contains("op");mu.classList.toggle("op",o);document.documentElement.style.overflow=document.body.style.overflow=o?"hidden":"";/* 12/22 UIUX C-1：開いても指（フォーカス）が MENU ボタンに残り、開いているかも伝えていなかった → 開いたら中の最初のリンクへ・閉じたら MENU ボタンへ戻す */try{var bt=$("#mnb"),pn=$(".pn",mu);if(bt)bt.setAttribute("aria-expanded",o?"true":"false");if(pn){pn.setAttribute("role","dialog");pn.setAttribute("aria-modal","true");pn.setAttribute("aria-label","メニュー")}if(o&&!was){var f=$("a,button",pn);if(f)f.focus({preventScroll:true})}else if(!o&&was&&bt)bt.focus({preventScroll:true})}catch(e){}};$("#mnb").onclick=function(){mo(true)};$(".bk",mu).onclick=function(){mo(false)};mu.addEventListener("touchmove",function(e){var p=$(".pn",mu);if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight+1)e.preventDefault()},{passive:false});mu.addEventListener("wheel",function(e){var p=$(".pn",mu);if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight+1)e.preventDefault()},{passive:false});addEventListener("keydown",function(e){if(e.key==="Escape"&&mu.classList.contains("op"))mo(false)});addEventListener("pageshow",function(){mo(false)});

/* ---- 府県の玉（選んだ所へ滑る・周りを光が回る） ---- */
function seg(box,list,cur,on){box.innerHTML='<i class="pill"></i>'+list.map(function(p){return '<button data-v="'+esc(p[0])+'">'+esc(p[1])+'</button>'}).join("");
  var pill=$(".pill",box);function mv(){var b=$("button.on",box);if(!b)return;pill.style.width=b.offsetWidth+"px";pill.style.transform="translateX("+(b.offsetLeft-4)+"px)";pill.style.left="4px"}
  /* 11/21 隠れている間に測ると幅0の玉になる（帯を1段にした時）→ 見えた時に測り直す */try{new ResizeObserver(function(){if(box.offsetWidth)mv()}).observe(box)}catch(e){}
  function set(v,user){$$("button",box).forEach(function(b){b.classList.toggle("on",b.dataset.v===v)});mv();var b=$("button.on",box);if(b&&user&&box.scrollWidth>box.clientWidth)box.scrollTo({left:b.offsetLeft-box.clientWidth/2+b.offsetWidth/2,behavior:"smooth"})}
  box.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;set(b.dataset.v,true);on(b.dataset.v)});
  set(cur);requestAnimationFrame(mv);addEventListener("resize",mv);if(document.fonts)document.fonts.ready.then(mv);return set}

/* ---- 昼と夜 ---- */
var cv=document.getElementById("stars"),drawn=0;
/* 11/19 owner「もっとリアルな小さな星の夜空と流れ星」→ 本物の空の決まりで描く：
   ・暗い星ほど数が多い（等級が1つ下がると約3倍）。ほとんどは髪の毛より細い点
   ・星の色は温度で違う（青白・白・薄い黄・橙）
   ・斜めに天の川（とても淡い光の帯＋細かい星の集まり＋暗い筋）
   ・明るい星だけ、空気のゆらぎで静かにまたたく（CSS の opacity だけ・軽い）
   ・流れ星は一瞬（0.5〜0.9秒）。頭が光って尾が細い。向きと長さは毎回ちがう。たまに明るい火球 */
var SC=["255,255,255","255,255,255","255,255,255","235,242,255","210,225,255","255,246,228","255,232,200","255,214,170"];
function stars(){var w=innerWidth,h=Math.min(document.body.scrollHeight,innerHeight*8),dp=Math.min(2,devicePixelRatio||1);if(drawn===w+"x"+h)return;drawn=w+"x"+h;
  cv.width=w*dp;cv.height=h*dp;cv.style.height=h+"px";var c=cv.getContext("2d");c.scale(dp,dp);var r=seed,x,y,bb,rr,g,m;
  function rnd(){r=(r*16807)%2147483647;return r/2147483647}
  function band(y,x){return Math.exp(-Math.pow((x*.62-y+y*.5+w*.15)/(w*.32),2))}
  for(var y0=0;y0<h;y0+=innerHeight){
    for(m=0;m<26;m++){x=rnd()*w;y=y0+rnd()*innerHeight;bb=band(y-y0,x);if(bb<.25)continue;
      rr=40+rnd()*110;g=c.createRadialGradient(x,y,0,x,y,rr);g.addColorStop(0,"rgba(190,200,235,"+(.035*bb).toFixed(3)+")");g.addColorStop(1,"rgba(190,200,235,0)");c.fillStyle=g;c.fillRect(x-rr,y-rr,rr*2,rr*2)}
    for(m=0;m<10;m++){x=rnd()*w;y=y0+rnd()*innerHeight;bb=band(y-y0,x);if(bb<.5)continue;
      rr=18+rnd()*40;g=c.createRadialGradient(x,y,0,x,y,rr);g.addColorStop(0,"rgba(5,8,16,.18)");g.addColorStop(1,"rgba(5,8,16,0)");c.fillStyle=g;c.fillRect(x-rr,y-rr,rr*2,rr*2)}}
  var n=Math.round(w*h/520);
  for(var i=0;i<n;i++){x=rnd()*w;y=rnd()*h;bb=band(y%innerHeight,x);if(rnd()>.35+bb*.65)continue;
    var mag=Math.pow(rnd(),3.2),sz=.22+mag*1.25,a=.18+mag*.8+rnd()*.12,col=SC[(rnd()*SC.length)|0];
    c.fillStyle="rgba("+col+","+Math.min(1,a).toFixed(3)+")";c.beginPath();c.arc(x,y,sz,0,7);c.fill();
    if(mag>.82){g=c.createRadialGradient(x,y,0,x,y,sz*6);g.addColorStop(0,"rgba("+col+",.28)");g.addColorStop(1,"rgba("+col+",0)");c.fillStyle=g;c.fillRect(x-sz*6,y-sz*6,sz*12,sz*12)}}
  twinkle(w,h)}
function twinkle(w,h){$$("#sky .tw").forEach(function(e){e.parentNode.removeChild(e)});var r=seed+7,sky=$("#sky"),hh=Math.min(h,innerHeight*3);function rnd(){r=(r*16807)%2147483647;return r/2147483647}
  var n=Math.round(w*hh/9000);for(var i=0;i<n;i++){var e=document.createElement("i");e.className="tw";var big=rnd()>.8;
    e.style.cssText="left:"+(rnd()*w).toFixed(1)+"px;top:"+(rnd()*hh).toFixed(1)+"px;--s:"+(big?2.4:1.5)+"px;--c:rgb("+SC[(rnd()*SC.length)|0]+");animation-duration:"+(2.5+rnd()*4).toFixed(2)+"s;animation-delay:-"+(rnd()*6).toFixed(2)+"s";sky.appendChild(e)}}
var shootT;function shoot(w){clearTimeout(shootT);if(!H.classList.contains("nt")||RM)return;
  /* 12/19 owner「流れ星へたすぎない？？」→ 3px の点＋細い尾（0から伸びて縮む・最初が速く最後がゆっくり）。動きは JS で --dx/--dy を出す（CSS の三角関数は端末で動かない事がある）。画面に固定・空の上（始まりは上の5〜22%）・中身の後ろ（#app より下・空より上）・15〜40秒に1回・大きいのは5% */
  shootT=setTimeout(function(){if(document.hidden||!H.classList.contains("nt"))return shoot();
    var big=Math.random()<.05,a=(15+Math.random()*22)*Math.PI/180,dir=Math.random()<.5?-1:1,len=big?200:90+Math.random()*70,dist=len*(1.3+Math.random()*.4),dur=big?1.0:.8+Math.random()*.2,
      W=innerWidth,Hh=innerHeight,x=W*(.15+Math.random()*.7),y=Hh*(.05+Math.random()*.17),dx=Math.cos(a)*dist*dir,x=dx<0?Math.max(x,Math.min(W-12,16-dx)):Math.min(x,Math.max(12,W-16-dx)),dy=Math.sin(a)*dist,ang=Math.atan2(dy,dx)*180/Math.PI,
      s=document.createElement("div");
    s.className="nbs"+(big?" big":"");s.setAttribute("aria-hidden","true");
    s.style.cssText="left:"+(x-len).toFixed(0)+"px;top:"+y.toFixed(0)+"px;--l:"+len.toFixed(0)+"px;--r:"+ang.toFixed(1)+"deg;--dx:"+dx.toFixed(0)+"px;--dy:"+dy.toFixed(0)+"px;--t:"+dur.toFixed(2)+"s";
    s.innerHTML="<i></i><b></b>";document.body.appendChild(s);setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},dur*1000+150);shoot()},w!=null?w:(15+Math.random()*25)*1e3)}
window.nbsTest=function(){shoot(10)};
function apply(n){H.classList.toggle("nt",n);try{localStorage.setItem("usagi_theme",n?"night":"day")}catch(e){}
  var src=REG.logo;/* 12/19 owner「丸い台いらない」：夜も台の無いロゴ（明るさは shin.css で控えめに） */$$("img[data-logo],#logo").forEach(function(i){i.src=src});
  $("#tg").setAttribute("aria-checked",n?"true":"false");var m=$('meta[name="theme-color"]');if(m)m.content=n?"#0A0E18":"#FFFFFF";
  if(n){stars();shoot()}}
$("#tg").addEventListener("click",function(e){var n=!H.classList.contains("nt");
  if(!document.startViewTransition||RM||document.hidden){apply(n);return}
  var kr=$("#tg .kn").getBoundingClientRect(),x=kr.left+kr.width/2+(n?34:-34),y=kr.top+kr.height/2,r=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));H.classList.add("vtt");
  var t=document.startViewTransition(function(){apply(n)});
  /* 12/6 全部押す点検：続けて押すと前の移りが飛ばされ「Transition was skipped」のエラーが出ていた→受け止める */t.ready.then(function(){H.animate({clipPath:["circle(0px at "+x+"px "+y+"px)","circle("+r+"px at "+x+"px "+y+"px)"]},{duration:760,easing:"cubic-bezier(.4,0,.2,1)",pseudoElement:"::view-transition-new(root)"})}).catch(function(){});
  var _rv=function(){H.classList.remove("vtt")};t.finished.then(_rv,_rv)});
addEventListener("load",function(){drawn=0;if(H.classList.contains("nt"))stars()});

/* 1/2 一覧の札の場所は「館の名前・市区・駅から」まで（番地まで出て3行になり、番地の途中で折れていた）。くわしい住所は1件の中で見せる */
var SHI=/^(市川市|市原市|四日市市|廿日市市|町田市|東村山市|武蔵村山市|羽村市|大町市|大和郡山市|郡山市|高市郡[^\d]{1,3}?[町村]|[^市区町村\d]{1,6}郡[^\d]{1,5}?[町村]|[^市区町村\d]{1,6}市[^市区町村\d]{1,5}区|[^市区町村\d]{1,6}[市区町村])(?!立)/;
function basho(v,p){var a=String(v||"").replace(/[　\s]*受付[：:].*$/,"").replace(/^([^。]{2,30})。.*$/,"$1").trim(),m=a.replace(/東京都/g,"\u0001").match(/^(.*)[\s　（(]*(?:\u0001|神奈川県|千葉県|埼玉県|茨城県|栃木県|群馬県|山梨県|大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県)(?!立)(.*)$/);
var n=m?m[1].replace(/\u0001/g,"東京都").replace(/[\s　（(]+$/,""):"",r=m?m[2]:a,q=r.match(SHI),c=q&&q[1];if(!c)return a||p||"";
if(n)return n.indexOf(c)>=0?n:n+"・"+c;r=r.slice(c.length);if(!m&&!/^[^\s　・]{0,14}?\d+(?:-|－|丁|番|[\s　（]|$)/.test(r))return a;
var e=r.match(/・([^・]*駅[^・]*)$/),k=r.match(/（([^）]*)）/)||r.match(/\d(?:丁目|番地?|号)?[\s　]+(.+)/);k=k&&!/台|駐車|\d{2}区画|^[\dB]+[F階]/.test(k[1])?k[1].trim():"";return c+(e?"・"+e[1]:k?"・"+(k.length<20?k:k.split(/[\s　]/)[0]):"")}
window.SHIN={reg:REG,basho:basho,$:$,$$:$$,el:el,esc:esc,TD:TD,shut:shut,HOL:HOL,seed:seed,diff:diff,md:md,dd:dd,IC:IC,RM:RM,countUp:countUp,counts:counts,bars:bars,sheet:sheet,closeSheet:closeSheet,seg:seg,
  onNav:function(f){navFn=f},navCur:navCur,main:$("#main"),data:JSON.parse((document.getElementById("d")||{textContent:"{}"}).textContent),
  ready:function(){apply(H.classList.contains("nt"));largeTitle();sellCta();noSelf();formHelp();/* 11/24 まちランキングは札の形（rkm.js）を全員に。前の形は ?mihon=0 */
  if(!/[?&]mihon=0/.test(location.search)&&/\/ranking(\.html)?$/.test(location.pathname)&&$("#grid")&&$("#d")){document.documentElement.classList.add("rkm");var _s=document.createElement("script");_s.src="/shin/rkm.js?v=5";_s.onerror=function(){document.documentElement.classList.remove("rkm")};document.body.appendChild(_s)}
  /* 11/19 表紙のボタン（/odekake#we・/kaiten#w=close）：# の後ろを下のバーのボタンと同じ動きにする */
  var hs=decodeURIComponent(location.hash.slice(1));if(hs&&navFn&&$('#nav [data-a="'+hs+'"]'))setTimeout(function(){navFn(hs);navCur(hs)},60)}};
/* 11/23 owner「収益化が何一つ上手くいってない」：よく見られる家と土地のページの1画面目に「いくらで売れるか無料で聞く（◯◯市）」を1つ。
   CFG.sell={u:行き先, ad:広告なら1, sm:小さな説明, n:街の名前, id:街の番号}。街が分からないページは、最後に見た街（tn_sell）か、えらぶと変わる。
   関西は自分の申し込み（/moushikomi）、関東は提携している査定（広告）。 */
/* 11/23 夜の見回り：解体ランキングの中に「補助金ランキングを見る」＝今のページへのリンクがあった。本文の中の、今のページそのものへのリンク（?や#の無い物）は隠す。 */
/* 11/23 申し込みの最後で止まる（7日で 連絡先まで3人・送信0）→ 送れない時に「どこを直すか」をその欄で見せる。
   前は1画面目が空でも「メールか電話を」と言い、直す欄に印も無く、文はボタンの下だけだった（forms.md G5-06・G5-25・C-10）。
   1. 場所が空なら、それを先に言う  2. 直す欄を赤い線で囲み、その下に同じ文を出して、そこへ動かす  3. 書き直したら消す */
function formHelp(){try{var f=$("#mf"),er=$("#er");if(!f||!er||!$("#sb"))return;
  function clr(){var o=document.getElementById("fhint");if(o&&o.parentNode)o.parentNode.removeChild(o);[].forEach.call(f.querySelectorAll(".fbad"),function(x){x.classList.remove("fbad")});[].forEach.call(f.querySelectorAll("[aria-invalid]"),function(x){x.removeAttribute("aria-invalid")})}
  function mark(el,msg){clr();if(!el)return;var box=el.closest("label.ag")||(el.type==="radio"?el.closest(".chs,.fl+div,div"):null)||el;box.classList.add("fbad");el.setAttribute("aria-invalid","true");
    var n=document.createElement("p");n.className="fhint";n.id="fhint";n.setAttribute("role","alert");n.textContent=msg;box.insertAdjacentElement("afterend",n);
    box.scrollIntoView({block:"center",behavior:RM?"auto":"smooth"});try{el.focus({preventScroll:true})}catch(e){}}
  document.addEventListener("click",function(e){if(!e.target.closest||!e.target.closest("#sb"))return;var pl=$("#pl");
    if(pl&&!pl.value.trim()){e.preventDefault();e.stopImmediatePropagation();er.textContent="お家の場所（市区町村まで）を書いてください";}},true);
  new MutationObserver(function(){var t=er.textContent.replace(/[​\s]/g,"");if(!t){clr();return}
    var em=$("#em"),tl=$("#tl"),el=/プライバシー|同意/.test(t)?$("#ag"):/メールアドレスか/.test(t)?((em&&em.value)?tl:em):/メール/.test(t)?em:/電話/.test(t)?tl:/場所|市区町村/.test(t)?$("#pl"):/お名前/.test(t)?$("#nm"):/ご用件|ご希望/.test(t)?f.querySelector("input[name=want]"):null;
    if(el)mark(el,er.textContent)}).observe(er,{childList:true,characterData:true,subtree:true});
  f.addEventListener("input",function(e){if(e.target.getAttribute("aria-invalid"))clr()});f.addEventListener("change",function(e){if(e.target.getAttribute("aria-invalid"))clr()});
}catch(e){}}
function noSelf(){try{var me=location.pathname.replace(/^\/shin(?=\/)/,"").replace(/\.html$/,"").replace(/\/$/,"")||"/";
  [].forEach.call(document.querySelectorAll("#main a[href]"),function(a){var h=a.getAttribute("href");if(!h||/[?#]/.test(h)||/^https?:/.test(h)||a.closest("nav,.menu,.tabs,.dchs,.opn,header,footer"))return;
    if((h.replace(/\.html$/,"").replace(/\/$/,"")||"/")!==me)return;var p=a.parentNode;if(p&&p.tagName==="P"&&p.textContent.trim()===a.textContent.trim())p.hidden=true;else a.hidden=true})}catch(e){}}
function sellUrl(s,t){return s.ad?s.u:s.u+(t&&t.id?"&machi="+encodeURIComponent(t.id):t&&t.n?"&pl="+encodeURIComponent(t.n):"")}
function sellCta(){try{var s=CFG.sell;if(!s||$("#sellc"))return;var t=s.n?{n:s.n,id:s.id||""}:null;
  if(s.n)try{sessionStorage.setItem("tn_sell",JSON.stringify(t))}catch(e){}
  if(!t)try{t=JSON.parse(sessionStorage.getItem("tn_sell")||"null")}catch(e){}
  function fq(){return $("#rq")||$("#q")}var a=document.createElement("a");a.id="sellc";a.className="sellc";
  if(s.ad){a.rel="nofollow sponsored noopener";a.target="_blank"}
  function draw(){var pk=!t&&fq();/* 11/28 夜の指摘：街を選ぶ前は押すとページ内の検索へ動くのに、リンク先が広告のままで分かりにくかった→選ぶ前はページ内の検索を指す */a.href=pk?"#"+(fq().id||"q"):sellUrl(s,t);if(s.ad){if(pk){a.removeAttribute("target")}else{a.target="_blank"}}a.setAttribute("data-k","売る入口｜"+location.pathname+(t?"｜"+t.n:""));
    a.innerHTML="<b>いくらで売れるか無料で聞く<span>（"+esc(t?t.n:fq()?"街をえらぶ":(s.any||"お住まいの街"))+"）</span></b><small>"+esc(pk&&s.ad?"街をえらぶと、外部の査定サイトが開きます（広告）":s.ad&&!/広告/.test(s.sm||"")?(s.sm?s.sm+"・":"")+"外部の査定サイトが開きます（広告）":(s.sm||"")).replace("（広告）",'<span style="white-space:nowrap">（広告）</span>')+"</small><i>›</i>"}
  draw();a.addEventListener("click",function(e){if(!t&&fq()){e.preventDefault();var q=fq();q.focus();q.scrollIntoView({block:"center",behavior:RM?"auto":"smooth"})}});
  addEventListener("tn-town",function(e){if(!e.detail||!e.detail.n)return;t=e.detail;try{sessionStorage.setItem("tn_sell",JSON.stringify(t))}catch(_){}draw()});/* 12/13 夜（Astra）P0：吹田を選んだ後に検索を「尼崎」へ打ち替えても、ボタンは吹田のまま＝申し込みに別の市が入った → 検索の字が選んだ街と違ったら、選んだ街を外して「街をえらぶ」に戻す */(function(){var q=fq();if(!q)return;function chk(){if(!t)return;var v=(q.value||"").replace(/\s/g,"");if(v===""||t.n.indexOf(v)<0&&v.indexOf(t.n)<0){t=null;try{sessionStorage.removeItem("tn_sell")}catch(_){}draw()}}q.addEventListener("input",chk);q.addEventListener("search",chk)})();
  var m=$("#main"),h=m&&m.querySelector(".hero"),qh=h&&h.querySelector(".qr-h");if(qh)qh.parentNode.insertBefore(a,qh);else if(h&&h.parentNode)h.parentNode.insertBefore(a,h.nextSibling);else if(m){var w=m.querySelector(".wrap")||m;w.insertBefore(a,w.firstChild)}
}catch(e){}}
/* 11/19 iPhone の設定アプリの形：大きい題は下へ流すと薄れて、上の細い帯に小さく収まる。帯を押すと一番上へ */
function largeTitle(){var h=$(".h1t");if(!h)return;var tb=document.createElement("button");tb.id="tb";tb.setAttribute("aria-label","一番上へ");tb.textContent=h.textContent;document.body.appendChild(tb);
  tb.onclick=function(){scrollTo({top:0,behavior:RM?"auto":"smooth"})};var q=0,on=false;
  function f(){q=0;var r=h.getBoundingClientRect(),p=Math.max(0,Math.min(1,(60-r.top)/70));/* 11/21 owner「下に行くと動くからたまに変になってる」→ 細い字の見本（lk-t1）では題を薄くしたり縮めたりせず、そのまま上へ流す */if(!RM&&!document.documentElement.classList.contains("lk-t1")){h.style.opacity=(1-p*.9).toFixed(3);h.style.transform="translateY("+(p*-6).toFixed(1)+"px) scale("+(1-p*.04).toFixed(3)+")"}
    var o=r.bottom<46;if(o!==on){on=o;tb.classList.toggle("on",o);H.classList.toggle("tbon",o)}}
  addEventListener("scroll",function(){if(!q)q=requestAnimationFrame(f)},{passive:true});f()}
})();
/* 11/20 数える：新しいページ（shin）には数える仕組みが無く、11/19夜の入れ替えから表示・クリックが数えられていなかった。前と同じ名前で /c へ送る（オーナーの端末は数えない） */
(function(){var O=false;try{O=localStorage.getItem("usagi_owner")==="1"}catch(e){}
  /* 関東（燈のサイト）の /c は書き込みに1日の上限がある → 表示は送らず（_middleware.js が数える）、カードを押した数だけを「操作」の枠（f=card・1日100まで）で送る。人気順に使う */
  var K=/kanto|lifenote/.test(location.hostname);
  var P=location.pathname.replace(/^\/shin(?=\/)/,"").replace(/\.html$/,"").replace(/\/$/,"")||"/",
      N={"/":"TOWN NOTE 入口","/odekake":"おでかけリスト","/illumination":"イルミネーション","/koyo":"紅葉ライトアップ","/ima":"いまから行ける","/tomari":"泊まり","/hatsuuri":"初売り・福袋","/nenmatsu":"年末年始のごみ・役所","/christmas":"クリスマス","/toshikoshi":"除夜の鐘・年越し","/hatsumode":"初詣","/fudosan-list":"不動産リスト","/okaimono":"おかいもの","/kaiten":"開店・閉店","/ikura":"いくら","/uru":"売る前・買う前に","/jikka":"実家ノート","/furusato":"ふるさと納税","/nesage":"値下がり","/otoku":"お得"}[P]||(/^\/o\//.test(P)?"1件ページ":(document.title.split("｜")[0]||P).slice(0,30));
  function s(k){if(O)return;if(K){var m=/^クリック：([^｜]*)｜(.*)$/.exec(k);if(!m)return;var u="/c?f=card&s="+encodeURIComponent(m[1].slice(0,16))+"&k="+encodeURIComponent(m[2].slice(0,40));try{if(!(navigator.sendBeacon&&navigator.sendBeacon(u,"")))fetch(u,{method:"POST",keepalive:true})}catch(e){}return}try{var b=JSON.stringify({k:k});if(!(navigator.sendBeacon&&navigator.sendBeacon("/c",b)))fetch("/c",{method:"POST",body:b,keepalive:true})}catch(e){}}
  window.SHIN_COUNT=s;
  /* 11/21 来た元・来訪：前のページ（assets/menu.js）だけが送っていて、shin に入れ替えた 11/19夜から「来た元」が 73→9 に落ちた。同じ名前・同じ分け方で1回の訪問に1度だけ送る（関東は _middleware.js が ?f= を数える・/c の上限があるので送らない） */
  if(!K&&!O&&!navigator.webdriver)try{
    var f=new URLSearchParams(location.search).get("f");
    if(f&&/^[A-Za-z0-9_-]{1,32}$/.test(f)&&sessionStorage.getItem("tn_f")!==f){sessionStorage.setItem("tn_f",f);s("来訪：SNS｜"+f)}
    if(!sessionStorage.getItem("tn_src")){sessionStorage.setItem("tn_src","1");var rr=document.referrer,hh="";try{hh=rr?new URL(rr).hostname:""}catch(e){}
      if(hh!==location.hostname)s(innerHeight<300?"機械：小さい窓":"来た元："+(!hh?"直接・アプリ":/google\./.test(hh)?"Google":/yahoo\./.test(hh)?"Yahoo":/bing\.|duckduckgo|copilot/.test(hh)?"Bing":/chatgpt|openai|perplexity|claude\.ai|gemini/.test(hh)?"AI":/threads\./.test(hh)?"Threads":/(^|\.)t\.co$|twitter\.|(^|\.)x\.com$/.test(hh)?"X":/instagram\./.test(hh)?"インスタ":/rakuten\./.test(hh)?"楽天":/pages\.dev$|townnote\.app$/.test(hh)?"もう片方のHP":"ほか（"+hh.slice(0,24)+"）"))}
  }catch(e){}
  /* 12/10 23:40 owner「データが足りない所はデータを取ろう」：どこから来た人がどのページに入ったか（入口）と、どこまで読んだか（読了）。関東も数える（クリックの形で送る） */
  if(!O&&!navigator.webdriver)try{
    if(!sessionStorage.getItem("tn_in")){sessionStorage.setItem("tn_in","1");var r2=document.referrer,h2="";try{h2=r2?new URL(r2).hostname:""}catch(e){}
      if(h2!==location.hostname){var sr=new URLSearchParams(location.search).get("f")?"SNS":!h2?"直接":/google\./.test(h2)?"Google":/yahoo\./.test(h2)?"Yahoo":/bing\.|duckduckgo/.test(h2)?"Bing":/chatgpt|openai|perplexity|gemini/.test(h2)?"AI":/facebook\./.test(h2)?"FB":/threads\./.test(h2)?"Threads":/(^|\.)t\.co$|twitter\.|(^|\.)x\.com$/.test(h2)?"X":/instagram\./.test(h2)?"インスタ":"ほか";s("クリック：入口｜"+sr+"→"+N.slice(0,30));/* 12/25 いちばん多い Facebook から、どのページに着いたか */if(/facebook\./.test(h2))s("クリック：FB着いた｜"+location.pathname.slice(0,40));
      /* 12/25 SNS から着いたのが人か自動の機械かを見分ける：アプリの中か・指でさわったか・10秒いたか（1回の訪れに1度ずつ） */
      var sm=/facebook\./.test(h2)?"FB":/threads\./.test(h2)?"Threads":/(^|\.)t\.co$|twitter\.|(^|\.)x\.com$/.test(h2)?"X":"";
      if(sm&&!K){s("クリック：見分け｜"+sm+"｜"+(/FBAN|FBAV|Instagram|Barcelona|Twitter/i.test(navigator.userAgent)?"アプリの中":"ブラウザ"));
        addEventListener("pointerdown",function(e){if(e.isTrusted)s("クリック：見分け｜"+sm+"｜さわった")},{once:true,passive:true,capture:true});
        setTimeout(function(){if(!document.hidden)s("クリック：見分け｜"+sm+"｜10秒いた")},10000)}
      /* 12/26 来た人の数に、開くだけの機械（投稿の下見など）が混ざっていた → どこから来た人も、自分の手でさわった・動かした時に1回だけ「人」と数える */
      var ht=0,hi=function(e){if(ht||!e.isTrusted)return;ht=1;s("クリック：人｜"+sr)};["pointerdown","wheel","keydown"].forEach(function(n){addEventListener(n,hi,{passive:true,capture:true})})}}
    var dp=0;addEventListener("scroll",function(){var H=document.documentElement.scrollHeight-innerHeight;if(H<200)return;var q=scrollY/H;var st=q>.9?90:q>.5?50:0;if(st>dp&&!(K&&st<90)){dp=st;s("クリック：読了"+st+"｜"+N.slice(0,36))}},{passive:true})
  }catch(e){}
  if(P==="/ikura")return;
  var r=document.referrer,out=r&&!/townnote|usagi-odekake|pages\.dev/.test(r);
  s("表示："+N+(out?"（外から）":""));
  document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a,button[data-k]");if(!a||e.target.closest(".hv"))return;
    var h=a.querySelector("h4,.t,b"),t=a.getAttribute("data-k")||(h?h.textContent:a.textContent)||"";t=t.replace(/[\u200b\u00ad]/g,"").replace(/\s+/g," ").trim().slice(0,60);if(t)s("クリック："+N+"｜"+t)},true)})();

/* 11/27 owner「改善点ない？」：解体のページが市のカード40枚で画面25枚分ある。見本 ?mihon=1 の時だけ、カードを隠して「市を選ぶ」ボタンだけにする（押すとその市のページ）。 */
(function(){try{if(!/[?&]mihon=1\b/.test(location.search)||!/\/kaitai(\.html)?$/.test(location.pathname))return;
  var st=document.createElement("style");st.textContent=".kt-hj{display:none!important}.kt-mhn{font-size:14px;line-height:1.8;margin:0 0 10px;color:inherit}.kt-ci a{font-size:15px!important;padding:10px 16px!important}";document.head.appendChild(st);
  function go(){var c=document.querySelector(".kt-ci");if(!c||c.previousElementSibling&&c.previousElementSibling.className==="kt-mhn")return;var p=document.createElement("p");p.className="kt-mhn";p.textContent="お住まいの市を選ぶと、その市の補助（上限・受付の期限・公式ページ）が開きます。";c.parentNode.insertBefore(p,c)}
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",go);else go()}catch(e){}})();
/* 12/5 owner「ゴミとか初売りとかどこにあるの」→ 点検 michi.yml：府県ごとのおでかけ・イルミ・紅葉、関東のおかいもの種類ページがどこからも押せなかった。一覧の下に「府県で見る」「種類で見る」を置く */
(function(){try{var p=location.pathname.replace(/\.html$/,"").replace(/^\/shin\//,"/"),R=window.SHIN&&SHIN.reg||{},sl=R.sl||{},h="",t="";
  var m=p.match(/^\/(odekake|illumination|koyo)(-[a-z]+)?$/);
  /* 1/2 季節が終わった紅葉のページ：中身0件なのに府県の絞り込みと「紅葉を府県で見る」（どれも0件）が並んでいた → 絞り込みを隠し、おでかけの府県へ */
  if(m&&m[1]==="koyo"){var dd=document.getElementById("d");if(dd&&!(JSON.parse(dd.textContent).items||[]).length){document.documentElement.classList.add("kara");m[1]="odekake"}}
  if(m){var nm={odekake:"おでかけ",illumination:"イルミネーション",koyo:"紅葉"}[m[1]];t=nm+"を府県で見る";h=Object.keys(sl).map(function(k){var u="/"+m[1]+"-"+sl[k];return u===p?"":'<a href="'+u+'">'+k+'</a>'}).join("")}
  else if(R.n==="関東"&&/^\/okaimono(-[a-z0-9]+)?$/.test(p)){var K=[["adultdiaper","大人用おむつ"],["alcohol","除菌アルコール"],["amazake","甘酒"],["bathclean","お風呂用洗剤"],["battery","乾電池"],["battery4","乾電池（単4）"],["beans","コーヒー豆"],["bleach","衣類の漂白剤"],["bodysoap","ボディソープ"],["catfood","キャットフード"],["catlitter","猫砂"],["churu","ちゅ〜る"],["citric","クエン酸"],["coffee","コーヒー"],["cola","コーラ・サイダー"],["conditioner","コンディショナー"],["contactsol","コンタクト保存液"],["copypaper","コピー用紙"],["cupnoodle","カップ麺"],["detergent","洗濯洗剤"],["diaper","おむつ"],["dish","食器用洗剤"],["dishwasher","食洗機用洗剤"],["dogfood","ドッグフード"],["dogtreat","犬のおやつ"],["floorsheet","床のシート"],["floss","フロス"],["gelball","ジェルボール"],["gloves","使い捨て手袋"],["handsoap","ハンドソープ"],["instcoffee","インスタントコーヒー"],["interdental","歯間ブラシ"],["jusou","重曹"],["kbleach","キッチン用漂白剤"],["longmilk","常温牛乳"],["mask","マスク"],["mayo","マヨネーズ"],["mirin","みりん"],["miso","みそ"],["mouthwash","マウスウォッシュ"],["mugicha","麦茶"],["noodle","うどん・そば"],["nuts","ミックスナッツ"],["oatmeal","オートミール"],["olive","オリーブオイル"],["papercup","紙コップ"],["pasta","パスタ"],["petsheet","ペットシーツ"],["powderdet","粉末洗剤"],["powdermilk","粉ミルク"],["rice","お米"],["sesameoil","ごま油"],["shampoo","シャンプー"],["soda","炭酸水"],["softener","柔軟剤"],["soy","しょうゆ"],["soymilk","豆乳"],["sports","スポーツドリンク"],["tea","お茶"],["tissue","ティッシュ"],["toiletclean","トイレ用洗剤"],["toothbrush","歯ブラシ"],["toothpaste","歯みがき粉"],["tp","トイレットペーパー"],["trash","ゴミ袋"],["trash70","大きいゴミ袋"],["vjuice","野菜ジュース"],["water","水"],["wettissue","ウェットティッシュ"],["wipes","おしりふき"]];t="種類ごとの最安を見る";h=K.map(function(x){return "/okaimono-"+x[0]===p?"":'<a href="/okaimono-'+x[0]+'">'+x[1]+'</a>'}).join("")}
  if(!h)return;var go=function(){if(document.getElementById("fkn"))return true;var f=document.querySelector("footer.ft");if(!f)return false;var w=f.closest(".wrap")||f;
    w.insertAdjacentHTML("beforebegin",'<nav class="wrap" id="fkn" aria-label="'+t+'"><style>#fkn{margin:28px auto 8px}#fkn h2{font:700 16px/1.3 var(--sans,inherit);margin:0 0 10px}#fkn div{display:flex;flex-wrap:wrap;gap:8px}#fkn a{display:inline-block;padding:8px 12px;border:1px solid var(--line,rgba(127,127,127,.35));border-radius:999px;color:inherit;text-decoration:none;font-size:14px;line-height:1.2}</style><h2>'+t+'</h2><div>'+h+'</div></nav>');return true};
  if(!go()){var mo=new MutationObserver(function(){if(go())mo.disconnect()});mo.observe(document.documentElement,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},8000)}}catch(e){}})();
/* 12/5 足す箱は、題の下の説明（短い字だけの行）の後に置く（題と説明の間に割り込まない） */
window.SHAFT=function(h){var a=h,n=h.nextElementSibling;while(n&&!n.querySelector("a,button,input,img,svg")&&(n.textContent||"").length<90&&!/^(SECTION|NAV|UL|OL|DETAILS)$/.test(n.tagName)&&!n.id){a=n;n=n.nextElementSibling}return a};
/* 12/5 「店の名前で探せる窓」：開店・閉店の一覧（/kaiten）の上に。来る人の多くは「〇〇 オープン いつ」と店の名前で探して来るのに、HPの中に店名で探す所が無かった。打つとすぐ下に出る（最大8件・押すとその店のページ） */
(function(){try{var p=location.pathname.replace(/\.html$/,"").replace(/^\/shin\//,"/");if(p!=="/kaiten")return;
  var go=function(){if(document.getElementById("kss"))return true;var dj=document.getElementById("d"),h=document.querySelector("main h1,#main h1,h1");if(!dj||!h)return false;
    var D;try{D=JSON.parse(dj.textContent).items||[]}catch(e){return true}
    var N=function(s){/* 12/16 SÉON と SEON を同じに（アクセントを外す） */s=String(s||"").normalize("NFKC");try{s=s.normalize("NFKD").replace(/[\u0300-\u036f]/g,"").normalize("NFC")}catch(e){}return s.toLowerCase().replace(/[\s　・\-ー]/g,"")},E=function(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
    D.forEach(function(x){x._n=N(x.t+" "+(x.a||"")+" "+(x.p||"")+" "+(x.hk||""))});
    window.SHAFT(h).insertAdjacentHTML("afterend",'<div id="kss" role="search"><style>#kss{margin:12px 0 4px;position:relative}#kss input{width:100%;box-sizing:border-box;padding:12px 14px;font-size:16px;border:1px solid var(--line,rgba(127,127,127,.4));border-radius:12px;background:var(--bg,transparent);color:inherit}#kss ol{list-style:none;margin:6px 0 0;padding:0;border-radius:12px;overflow:hidden;border:1px solid var(--line,rgba(127,127,127,.3))}#kss ol:empty{display:none}#kss li a{display:block;padding:10px 14px;color:inherit;text-decoration:none;border-top:1px solid var(--line,rgba(127,127,127,.2))}#kss li:first-child a{border-top:0}#kss li b{display:block;font-size:15px}#kss li small{font-size:12px;opacity:.75}</style><input type="search" id="kssi" placeholder="お店の名前で探す（例：スタバ）" autocomplete="off" aria-label="お店の名前で探す"><ol id="ksso"></ol></div>');
    var inp=document.getElementById("kssi"),ol=document.getElementById("ksso");
    inp.addEventListener("input",function(){var q=N(inp.value);if(!q){ol.innerHTML="";return}
      /* 12/15 夜の指摘：街ランキングを押しても候補8件だけ・期間も合わない → ランキングから来た時は、その街のこの2か月の店（数えた条件と同じ）を全部出す */var KY=function(s){var a=String(s||"").normalize("NFKC").replace(/^(東京都|大阪府|京都府|北海道|.{2,3}県)/,"");var m=a.match(/^([^\s]{1,5}?市[^\s]{1,4}?区|[^\s]{1,5}?区|[^\s]{1,6}?[市町村])/);return m?m[1]:""};var rk=inp.dataset.rk&&inp.value===inp.dataset.rk;var r=D.filter(function(x){return rk?((x.w==="soon"||x.w==="done")&&KY(x.a)===inp.value):x._n.indexOf(q)>=0});if(!rk)r=r.slice(0,8);
      ol.innerHTML=(rk?'<li><a href="#" onclick="return false"><small>'+E(inp.value)+'：この2か月の開店 '+r.length+'店</small></a></li>':"")+(r.length?r.map(function(x){var u=x.sp||x.u||"#";/* 12/6 1店ページの無い店（チェーンのコンビニ等）を /kaiten/印 へ飛ばして 404 になっていた */return '<li><a href="'+E(u)+'" data-k="開店｜店名で探す"><b>'+E(x.t)+'</b><small>'+E(x.d||"")+(x.a?"・"+E(x.a):"")+'</small></a></li>'}).join(""):'<li><a href="#" onclick="return false"><small>見つかりませんでした。別の言い方でも試してください。</small></a></li>')});
    return true};
  if(!go()){var mo=new MutationObserver(function(){if(go())mo.disconnect()});mo.observe(document.documentElement,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},8000)}}catch(e){}})();
/* 12/5 「帰省した時の実家どうする」：年末年始は家族が実家に集まる数少ない時期。実家・空き家と売る前にのページの上に、話しておく5つ（12/1〜1/10だけ） */
(function(){try{var p=location.pathname.replace(/\.html$/,"").replace(/^\/shin\//,"/");if(!/^\/(jikka\/?|uru)$/.test(p))return;
  var md=new Date(new Date().getTime()+9*36e5).toISOString().slice(5,10);if(!(md>="12-01"||md<="01-10"))return;
  var go=function(){if(document.getElementById("kis"))return true;var h=document.querySelector("main h1,#main h1,h1");if(!h)return false;
    var Q=[["名義はだれ？","親の家の名義を確かめておく。相続した家の名義の書き換え（相続登記）は2024年4月から義務になり、相続を知ってから3年以内です。"],
      ["だれも住まなくなったら？","売る・貸す・そのまま持つ、の3つ。家族の考えを一度だけでも聞いておくと、あとで揉めにくくなります。"],
      ["空き家のままだと税金は？","手入れされない空き家と市に決められると、土地の税金の軽くなる分が外れることがあります（2023年12月から対象が広がりました）。"],
      ["片付けはいつ・だれが？","荷物の量と、だれが・いつ手を付けるかだけ決めておく。年末の大掃除のついでに、1部屋だけ見ておくのもおすすめです。"],
      ["今いくらくらい？","売るか決めていなくても、今の値段の目安を知っておくと話が進みます。相続した空き家を売る時は、条件を満たすと税金が軽くなる特例もあります。"]];
    window.SHAFT(h).insertAdjacentHTML("afterend",'<details id="kis" aria-label="帰省した時に話しておくこと"><style>#kis summary{display:block;padding:0;cursor:pointer;list-style:none}#kis summary::after{display:none}#kis summary::-webkit-details-marker{display:none}#kis summary h2:after{content:"＋";float:right;opacity:.55;font-weight:400}#kis[open] summary h2:after{content:"−"}#kis summary p{margin:0;font-size:13px;opacity:.9}html:not(.nt) #kis summary p{color:#34373F;opacity:1}#kis[open] summary p{margin-bottom:10px}#kis{margin:14px 0 18px;padding:16px 16px 14px;background:#fff;border-radius:18px;box-shadow:0 8px 24px rgba(20,50,110,.10)}html.nt #kis{background:#171d2e;box-shadow:none}#kis h2{margin:0 0 4px;font-size:17px;line-height:1.4}#kis>p{margin:0 0 10px;font-size:13px;opacity:.8}#kis ol{margin:0;padding:0 0 0 1.3em}#kis li{margin:0 0 9px;font-size:14px;line-height:1.6}#kis li b{display:block}#kis a.kisb{display:inline-block;margin:4px 0 2px;padding:10px 14px;border-radius:999px;border:1px solid currentColor;color:inherit;text-decoration:none;font-size:14px}</style><summary data-k="帰省｜開く"><h2>年末年始、実家に帰ったら話しておく5つ</h2><p>家族がそろう時期だからこそ、5分だけ。押すと開きます。</p></summary><ol>'+Q.map(function(q){return '<li><b>'+q[0]+'</b>'+q[1]+'</li>'}).join("")+'</ol><a class="kisb" href="/ikura" data-k="帰省｜いくら">今の値段の目安を見る（30秒）</a></details>');return true};
  if(!go()){var mo=new MutationObserver(function(){if(go())mo.disconnect()});mo.observe(document.documentElement,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},8000)}}catch(e){}})();
/* 12/5 「新しいお店が多い街」：開店の一覧（/kaiten）の店名の窓の下に。この2か月の開店（これから＋開いた）を街（政令市は区まで）ごとに数えて上位8つ。押すとその街の店が窓に出る */
(function(){try{var p=location.pathname.replace(/\.html$/,"").replace(/^\/shin\//,"/");if(p!=="/kaiten")return;
  var go=function(){if(document.getElementById("kmr"))return true;var inp=document.getElementById("kssi")||document.getElementById("kq"),dj=document.getElementById("d"),its=document.querySelectorAll(".it[data-s][data-d]");if(!inp||(!dj&&!its.length))return false;
    var A=[],T=new Date(Date.now()-60*864e5).toISOString().slice(0,10);
    if(dj){try{(JSON.parse(dj.textContent).items||[]).forEach(function(x){if(x.w==="soon"||x.w==="done")A.push(x.a||"")})}catch(e){return true}}
    else [].forEach.call(its,function(e){if(e.dataset.k!=="close"&&e.dataset.d>=T)A.push(e.dataset.s.replace(/^.*?\s(?=\S*[市区町村])/,""))});
    var C={};A.forEach(function(s){var a=String(s).normalize("NFKC").replace(/^(東京都|大阪府|京都府|北海道|.{2,3}県)/,"");
      var m=a.match(/^([^\s]{1,5}?市[^\s]{1,4}?区|[^\s]{1,5}?区|[^\s]{1,6}?[市町村])/);if(!m)return;var c=m[1];C[c]=(C[c]||0)+1});
    var R=Object.keys(C).filter(function(k){return C[k]>=3&&!Object.keys(C).some(function(o){return o!==k&&o.indexOf(k)===0})}).sort(function(a,b){return C[b]-C[a]}).slice(0,8);if(R.length<3)return true;
    var E=function(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
    (document.getElementById("kss")||inp).insertAdjacentHTML("afterend",'<div id="kmr"><style>#kmr{margin:10px 0 6px}#kmr p{margin:0 0 6px;font-size:13px;opacity:.8}#kmr .r{display:flex;gap:8px;overflow-x:auto;padding:2px 0 4px;scrollbar-width:none;-webkit-mask-image:linear-gradient(90deg,#000 85%,transparent);mask-image:linear-gradient(90deg,#000 85%,transparent)}#kmr .r::-webkit-scrollbar{display:none}#kmr button{flex:none;padding:8px 12px;border-radius:999px;border:1px solid var(--line,rgba(127,127,127,.35));background:transparent;color:inherit;font-size:14px;cursor:pointer}#kmr button.on{background:var(--ac,#2f6fed);border-color:transparent;color:#fff}#kmr button em{font-style:normal;margin-left:4px;font-size:12px;opacity:.7}#kmr button i{font-style:normal;font-size:11px;opacity:.6;margin-right:4px}#kmr a.wk{display:block;margin:0 0 10px;padding:12px 14px;border-radius:12px;border:1px solid var(--line,rgba(127,127,127,.35));color:inherit;text-decoration:none;font-weight:700}</style><a class="wk" href="/kaiten-week" data-k="開店｜今週オープン">今週オープンのお店を見る →</a><p>新しいお店が多い街（この2か月）</p><div class="r">'+R.map(function(k,i){return '<button type="button" data-q="'+E(k)+'" data-k="開店｜街ランキング"><i>'+(i+1)+'</i>'+E(k)+'<em>'+C[k]+'店</em></button>'}).join("")+'</div></div>');
    document.getElementById("kmr").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;if(window.TNKT_CITY){var on=window.TNKT_CITY(window.TNKT_CITY0()===b.dataset.q?"":b.dataset.q);[].forEach.call(this.querySelectorAll("button"),function(x){x.setAttribute("aria-pressed",x.dataset.q===on);x.classList.toggle("on",x.dataset.q===on)});var g=document.getElementById("grid")||inp;g.scrollIntoView({block:"start",behavior:"smooth"});return}inp.dataset.rk=b.dataset.q;inp.value=b.dataset.q;inp.dispatchEvent(new Event("input"));try{var u=new URL(location.href);u.searchParams.set("m",b.dataset.q);history.replaceState(null,"",u)}catch(_){}inp.scrollIntoView({block:"start",behavior:"smooth"})});
    try{var m0=new URLSearchParams(location.search).get("m");if(m0&&window.TNKT_CITY){[].forEach.call(document.querySelectorAll("#kmr button"),function(x){var o=x.dataset.q===window.TNKT_CITY0();x.setAttribute("aria-pressed",o);x.classList.toggle("on",o)})}else if(m0){inp.dataset.rk=m0;inp.value=m0;inp.dispatchEvent(new Event("input"))}}catch(_){}
    return true};
  if(!go()){var mo=new MutationObserver(function(){if(go())mo.disconnect()});mo.observe(document.documentElement,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},8000)}}catch(e){}})();
/* 12/23 天気が後から入って一覧が約110px下へずれ、押し間違えた → 場所（min-height）を先に取る */
/* 12/5 「今週末の天気」：おでかけの一覧の上に、土日の天気・気温・雨の確率（Open-Meteo・鍵なし）。雨が50%以上の日があれば「雨の日も行ける所」へ */
(function(){try{var p=location.pathname.replace(/\.html$/,"").replace(/^\/shin\//,"/");if(p!=="/odekake")return;
  var K=/kanto|life/.test(location.hostname),LA=K?35.68:34.69,LO=K?139.69:135.50,CT=K?"東京":"大阪";/* 12/15 夜：埼玉を選んでも天気は東京だった→選んだ県の代表地点に */try{var PP={"東京":[35.68,139.69,"東京"],"神奈川":[35.44,139.64,"横浜"],"埼玉":[35.86,139.65,"さいたま"],"千葉":[35.61,140.12,"千葉"],"茨城":[36.34,140.45,"水戸"],"栃木":[36.56,139.88,"宇都宮"],"群馬":[36.39,139.06,"前橋"],"大阪":[34.69,135.50,"大阪"],"京都":[35.01,135.77,"京都"],"兵庫":[34.69,135.20,"神戸"],"奈良":[34.69,135.83,"奈良"],"滋賀":[35.00,135.87,"大津"],"和歌山":[34.23,135.17,"和歌山"]},q0=(new URLSearchParams(location.search).get("p")||"").replace(/[都府県]$/,"");if(PP[q0]){LA=PP[q0][0];LO=PP[q0][1];CT=PP[q0][2]}}catch(_){}
  var W=function(c){return c<=1?"晴れ":c<=3?"くもり":c<=48?"きり":c<=67||(c>=80&&c<=82)?"雨":c<=77||(c>=85&&c<=86)?"雪":"雷雨"};
  var go=function(){if(document.getElementById("tnk"))return true;var h=document.querySelector("main h1,#main h1,h1");if(!h)return false;
    window.SHAFT(h).insertAdjacentHTML("afterend",'<div id="tnk" aria-live="polite"><style>#tnk{margin:10px 0 4px;font-size:13px;line-height:1.5;min-height:72px}@media(min-width:700px){#tnk{min-height:40px}#tnk .r .h{flex:none!important}#tnk .r span.d{flex:none!important;padding:8px 14px!important}}@media(max-width:380px){#tnk{font-size:12px}}#tnk .r{display:flex;gap:8px;flex-wrap:wrap;align-items:center}#tnk b{font-weight:700}#tnk .h{flex:1 0 100%;display:flex;align-items:baseline;justify-content:space-between;gap:12px}#tnk span.d{flex:1 1 0;white-space:nowrap;text-align:center;padding:9px 4px;border-radius:14px;background:var(--card,#fff);box-shadow:0 6px 18px -12px rgba(30,40,70,.35)}#tnk a{color:inherit;display:inline-flex;align-items:center;min-height:34px}#tnk small{opacity:.85;font-size:12px}</style></div>');
    var box=document.getElementById("tnk");
    fetch("https://api.open-meteo.com/v1/forecast?latitude="+LA+"&longitude="+LO+"&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=Asia%2FTokyo&forecast_days=8").then(function(r){return r.json()}).then(function(j){
      var d=j.daily,out=[],rain=false;for(var i=0;i<d.time.length&&out.length<2;i++){var w=new Date(d.time[i]+"T12:00:00Z").getUTCDay();if(w!==6&&w!==0)continue;if(w===6&&out.length)break;/* 日曜に開いた時は、今日の日曜だけ（次の土曜を混ぜない） */
        var pr=d.precipitation_probability_max[i];if(pr>=50)rain=true;out.push('<span class="d">'+(w===6?"土":"日")+" "+(+d.time[i].slice(5,7))+"/"+(+d.time[i].slice(8))+' <b>'+W(d.weather_code[i])+'</b> '+Math.round(d.temperature_2m_max[i])+"°/"+Math.round(d.temperature_2m_min[i])+"° 雨"+pr+"%</span>")}
      if(!out.length){box.remove();return}
      box.innerHTML=box.innerHTML+'<div class="r"><span class="h"><span>今週末の天気（'+CT+'）</span><small>天気：Open-Meteo</small></span>'+out.join("")+(rain?'<a href="#" id="tnka" data-k="おでかけ｜天気→雨の日も">雨の日も行ける所 →</a>':"")+'</div>';
      var a=document.getElementById("tnka");if(a)a.onclick=function(e){e.preventDefault();var b=[].filter.call(document.querySelectorAll("#st button"),function(x){return /雨の日も/.test(x.textContent)})[0];if(b)b.click()};
    }).catch(function(){box.remove()});
    return true};
  if(!go()){var mo=new MutationObserver(function(){if(go())mo.disconnect()});mo.observe(document.documentElement,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},8000)}}catch(e){}})();
/* 12/14 夜の競合調べ：入力中に下のナビが残り、押し間違えて別の画面へ飛ぶ → 字を打っている間は下のナビを隠す */
(function(){var h=document.documentElement,st=document.createElement("style");st.textContent="html.kbd .nav{transform:translateY(160%);opacity:0;pointer-events:none;transition:transform .2s,opacity .2s}";document.head.appendChild(st);function ty(e){var t=e.target;return t&&(t.tagName==="TEXTAREA"||(t.tagName==="INPUT"&&!/^(radio|checkbox|button|submit|range|color|file)$/.test(t.type)))}document.addEventListener("focusin",function(e){if(ty(e))h.classList.add("kbd")});document.addEventListener("focusout",function(e){if(ty(e))setTimeout(function(){var a=document.activeElement;if(!(a&&ty({target:a})))h.classList.remove("kbd")},60)})})();
/* 12/14 夜 UIUX：/kaitai-ranking の府県ボタンが新しい皮では効かなかった（元ページの head の script が皮に入らない）→ ここで押した時に絞る */
(function(){document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".kt-f button");if(!b)return;var f=b.parentNode,p=b.getAttribute("data-p")||"",sc=f.closest("section")||document;[].forEach.call(f.querySelectorAll("button"),function(x){x.classList.toggle("on",x===b)});[].forEach.call(sc.querySelectorAll("tbody tr[data-p]"),function(r){r.style.display=(!p||r.getAttribute("data-p")===p)?"":"none"})})})();
/* 12/14 夜 UIUX：解体の計算で、再読込すると欄は40坪なのにボタンは30坪のまま（ブラウザが欄だけ戻す）→ 欄の値にボタンを合わせる */
(function(){function s(){var i=document.getElementById("kt-tsubo");if(!i)return;[].forEach.call(document.querySelectorAll(".kt-q button"),function(b){b.classList.toggle("on",b.getAttribute("data-v")===i.value)})}addEventListener("pageshow",function(){s();setTimeout(s,300)});document.addEventListener("DOMContentLoaded",s)})();

/* 12/14 夜 UIUX：店名で検索中に「話題の初出店」が上に残り、同じ店が2回出た → 検索中は初出店をたたむ */
(function(){document.addEventListener("input",function(e){var i=e.target;if(!i||!i.closest||!i.closest("#kss"))return;var f=document.getElementById("kft");if(f)f.style.display=i.value.trim()?"none":""})})();

/* 12/16 夜の調べ⑥・12/17 683：詳しいページから一覧へ戻ると、選んでいた条件（日付・種類・地域）が消えた → 一覧（?つき）から来た時は、同じ一覧へのリンクを条件つきに（開店・おでかけ・初詣など全部） */
(function(){try{if(location.pathname.split("/").filter(Boolean).length<2)return;var r=new URL(document.referrer);if(r.origin!==location.origin||!r.search)return;var rp=r.pathname.replace(/^\/shin\//,"/").replace(/\.html$/,"");var f=function(){document.querySelectorAll("a[href]").forEach(function(a){var h=a.getAttribute("href");if(h&&h.charAt(0)==="/"&&h.indexOf("?")<0&&h.replace(/\.html$/,"")===rp)a.href=r.pathname+r.search})};document.readyState==="loading"?document.addEventListener("DOMContentLoaded",f):f();addEventListener("load",f);setTimeout(f,1500)}catch(e){}})();

/* 12/20 owner「お出かけ・不動産・お買い物・その他も統一できる所はする」「お買い物だけ表紙ないけど、なんかお洒落なのないの？」（README-k6）
   ＋11:33「改善点は？」「早く・動作も」（README-k7：押した時だけの動き・ページを移る動き）＋13:42「イラスト手抜き」「字が切れてる」（README-k8：絵をやめ本物の写真と何の数か分かる字）
   → 動き比べの B（tn_ab5=1・sora.js の AB5 と同じ決め方）だけ html.k6。?mr=1/0 はこの回（タブ）のあいだ覚えて、サブページへ移っても組が変わらない。動きは押した時と数え上げ1回だけ */
(function(){try{var D=document,H=D.documentElement,a5="1";/* 12/20 18:57 owner「全員に出しなよ・ただの運・比べになってない」→ 動き比べをやめ、新しい形（B）を全員に。前の形は ?mr=0 だけ */var q=/[?&]mr=([01])/.exec(location.search);if(q){a5=q[1];try{sessionStorage.setItem("tn_mr",a5)}catch(_){}}else{var sm=null;try{sm=sessionStorage.getItem("tn_mr")}catch(_){}if(sm==="0"||sm==="1")a5=sm}
  if(a5!=="1"||(window.matchMedia&&matchMedia("(prefers-reduced-motion:reduce)").matches))return;
  var P=location.pathname,kind=/^\/odekake/.test(P)?"od":/^\/fudosan/.test(P)?"ie":/^\/okaimono/.test(P)?"ka":/^\/kaiten/.test(P)?"kt":"";
  H.classList.add("k6");if(kind)H.classList.add("k6"+kind);
  /* 12/23 頭の大きい数と写真が、ページを見せた後から入って下が最大380pxずれていた（家と土地 CLS 0.36〜0.49・おかいもの 0.45）→ 4つの一覧だけ、入るまで見せるのを待つ（__sorv。長くても1.5秒） */
  if(/^\/(odekake|fudosan-list|okaimono|kaiten)(-(osaka|kyoto|hyogo|nara|shiga|wakayama|tokyo|kanagawa|saitama|chiba|ibaraki|tochigi|gunma))?(\.html)?\/?$/.test(P))window.__k6w=1;
  /* ページを移る時の動き（B だけ・対応しない端末は今のまま） */var vt=D.createElement("style");vt.textContent="@view-transition{navigation:auto}";D.head.appendChild(vt);
  var $=function(s,r){return (r||D).querySelector(s)},$$=function(s,r){return [].slice.call((r||D).querySelectorAll(s))};
  function count(el,to){var s=performance.now();(function f(k){var p=Math.min(1,(k-s)/1000),e=1-Math.pow(1-p,3);el.textContent=Math.round(to*e).toLocaleString("ja-JP");if(p<1)requestAnimationFrame(f)})(s)}
  var src=function(i){return i?(i.currentSrc||i.getAttribute("src")||""):""},tx=function(e){return e?(e.textContent||"").replace(/[\u200b]/g,"").trim():""},esc=function(t){return String(t).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
  /* 12/20 13:42 owner「イラスト手抜き」「意味わからない」→ 絵をやめ、本物の写真＋何の数か分かる字（README-k8） */
  /* おかいもの：いま一番値下がりした品（いま値下がり中の1枚目）の写真と値段 */
  function kaCov(h){var c=$(".nxdc");if(!c)return false;var pr=tx($("small strong",c)),per=tx($("small",c)).replace(pr,"").trim(),dr=tx($(".nxdr",c)).replace(/[\u2212-]/,""),nm=tx($("b",c));if(!nm||!pr)return false;var mn9="";
    try{var K=c.getAttribute("data-k"),dd=(window.SHIN||{}).data||{},cc=(dd.cats||[]).filter(function(q){return q.k===K})[0];if(cc&&cc.o&&cc.o.length){var mu=Math.min.apply(null,cc.o.map(function(o){return o.u}));if(isFinite(mu)){var ms=(mu<10?Math.round(mu*10)/10:Math.round(mu)).toLocaleString("ja-JP")+"円";if(ms!==pr)mn9=nm+"でいちばん安いのは"+per+" "+ms+"（別の品）"}}}catch(_){}
    var a=D.createElement("a");a.className="k8cov ka";a.href="#dpx";a.innerHTML='<span class="ph"><img alt="" src="'+esc(src($("img",c)))+'"></span><span class="tx"><span class="lb">いま一番値下がりした品</span><span class="nm">'+esc(nm)+'</span><span class="big"><b>'+esc(pr.replace(/円/,""))+'</b><span>円<br>'+esc(per)+'</span></span>'+(dr?'<span class="dn">↓ '+esc(dr)+' 安い（30日の高値より）</span>':"")+'<span class="sub">この品の30日でいちばん安い値段・送料込み</span>'+(mn9?'<span class="sub">'+esc(mn9)+'</span>':'')+'</span>';h.after(a);return true}
  /* 家と土地：地価がいちばん上がった街（順位の1位）と、その府県の街の写真 */
  function ieCov(h){var b=$("#rk li button");if(!b||!$(".tn b",b))return false;var nm=tx($(".tn b",b)),sub=tx($(".tn small",b)),up=tx($("strong",b)),pf=sub.split("・")[0];
    var pi=$('.pbr[data-p="'+pf+'"] img')||$(".pbr img");var cap="",ps=$$("p,small,div,span").filter(function(e){var t=e.textContent;return /^\s*写真：/.test(t)&&/Wikimedia/.test(t)&&t.length<600});if(ps.length){var m=tx(ps[ps.length-1]).match(/写真：\s*([^（(]+)[（(]/);if(m)cap="写真："+m[1].trim()}
    var a=D.createElement("a");a.className="k8cov ie";a.href="#rk";a.innerHTML='<span class="ph"><img alt="" src="'+esc(src(pi))+'"></span><span class="tx"><span class="lb">地価がいちばん上がった街</span><span class="row"><span class="nm">'+esc(nm)+'</span><span class="big"><b>'+esc(up)+'</b><span>前の年より<br>地価が上がった</span></span></span><span class="sub">'+esc(sub)+'</span></span>'+(cap?'<span class="cap">'+esc(cap)+'</span>':"");h.after(a);return true}
  var tries=0;(function hud(){var hero=$(".hero"),t=hero&&$(".h1t",hero);
    if(kind&&t&&!$(".k6hud",hero)){var n=0,u="",b;
      if(kind==="od"){b=$("p.dl b",hero);n=b?+(b.dataset.n||b.textContent):0;u="件<br>きょう開いている"}
      if(kind==="kt"){b=$("p.dl b",hero);n=b?+b.textContent:0;u="件<br>開店・閉店"}
      if(kind==="ie"){var ht=((($(".h1p",hero)||{}).textContent)||"").replace(/[\u200b]/g,"");n=+((ht.match(/(\d+)/)||[0,0])[1]);u=/売れた|値段/.test(ht)?"の街の<br>値段と地価":"の街の<br>地価"}
      if(kind==="ka"){b=$("#ch b");n=b?+b.textContent:0;u="種類<br>いちばん安い値段"}
      if(!n&&tries>30){window.__k6w=0;return}/* 1/2 数の無い1件のページで、開いて3秒後に日付だけの札が割りこみ、中身が40pxほど下へずれていた → 数が無ければ出さない */if(n>0){t.style.removeProperty("font-size");setTimeout(function(){t.style.removeProperty("font-size")},400);
        var d=new Date(Date.now()+324e5),h=D.createElement("div");h.className="k6hud";
        var ln=0;$$("details>summary").forEach(function(sm){var m=(sm.textContent||"").replace(/[\u200b\s]/g,"").match(/^(?!.*ページ一覧).*一覧.*（(\d+)件）$/);if(m&&!ln)ln=+m[1]});var lh="";/* 12/20 19時 手本A：小さい行が「更新」の札の下にもぐり、頭の行が画面より広くなっていた（開いた板まで 414px に）→ 数字の下に全幅の1行で別に置く *//* 12/21 C-2：開店の「載せているお店 368」はお店ではなく一覧のリンクの数（同じチェーンの店・関連ページ込み）で、大きい数 322 と食い違って見えた → 開店では出さない（大きい数がお店の数） */if(ln&&ln!==n&&kind!=="ka"&&kind!=="kt")lh='<small class="k9ln">'+(kind==="ie"?"載せている街 ":kind==="kt"?"載せているお店 ":"載せている催し ")+ln.toLocaleString("ja-JP")+(kind==="ie"?"（地価がある街 "+n+"）":"")+'</small>';
        h.innerHTML='<div class="k6num"><b>'+(n>0?"0":"")+'</b><span>'+(n>0?u:"")+'</span></div><div class="k6chip"><i></i>'+(d.getUTCMonth()+1)+"/"+d.getUTCDate()+' 更新</div>'+(n>0?lh:"");t.after(h);if(n>0)count($("b",h),n);
}}
    var hd=$(".k6hud"),cv=!(kind==="ka"||kind==="ie")||!!$(".k8cov");if(hd&&!cv)cv=kind==="ka"?kaCov(hd):ieCov(hd);
    var done=kind&&hd&&cv;if(done)window.__k6w=0;else if((tries+=tries<12?.3:1)<100)setTimeout(hud,tries<12?30:100)})();
  /* 押した時：指の所から光の輪（0.55秒）。沈むのは CSS の :active */
  D.addEventListener("pointerdown",function(e){var c=e.target.closest&&e.target.closest(".cd,.krw,.nxk,.nxdc,.pbr,#rk button,.kd,.fc,#sellc");if(!c)return;var r=c.getBoundingClientRect(),s=D.createElement("span");s.className="k7rip";s.style.left=(e.clientX-r.left)+"px";s.style.top=(e.clientY-r.top)+"px";var cs=getComputedStyle(c);if(cs.position==="static")c.style.position="relative";if(cs.overflow!=="hidden")c.style.overflow="hidden";c.appendChild(s);setTimeout(function(){if(s.parentNode)s.parentNode.removeChild(s)},600)},{passive:true});
  /* 絞り込みを替えた時だけ、一覧がすっと入れ替わる */
  D.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".seg button,.chip,.nxmt button,.kd,#kmr button");if(!b)return;setTimeout(function(){$$("#grid,#list,.kgp,.kg,#rk,.nxg").forEach(function(l){l.classList.remove("k7sw");void l.offsetWidth;l.classList.add("k7sw")})},30)});
}catch(e){}})();

/* 12/20 16:35 手本⑤（owner「完全に直して本番にだせ」）：「アマガサキダウンタウ／ン」「ローソン S久里浜医療センター／店」とカナや1字が次の行に落ちた → B の開店の行・ホームの写真の列の題を字の種類の境だけで折る（wb）＋最後の1〜2字だけ落ちる時は字を少し詰めて1行に */
(function(){var D=document,H=D.documentElement;if(!H.classList.contains("k6"))return;
  function kd(c){var o=c.charCodeAt(0);return o>=0x3040&&o<=0x309f?"h":(o>=0x30a0&&o<=0x30ff)||c==="ー"?"k":o>=0x4e00&&o<=0x9fff?"c":/[\s　・]/.test(c)?"s":/[（(]/.test(c)?"o":"a"}
  function wb(e){var t=e.textContent;if(e.childElementCount||!t||t.length<6)return;var out=[],pv="";for(var i=0;i<t.length;i++){var c=t[i],k=kd(c);if(out.length&&pv!=="s"&&k!=="s"&&k!==pv&&(k==="o"||(pv==="h"&&k!=="h")||((k==="a")!==(pv==="a")&&!/\d/.test(c))))out.push("\u200b");out.push(c);if(k==="s")out.push("\u200b");pv=k}var j=out.join(""),z=j.lastIndexOf("\u200b");if(z>0&&j.slice(z+1).replace(/[\s　]/g,"").length<=2)j=j.slice(0,z)+j.slice(z+1);e.textContent=j}
  function lastDrop(e){var n=e.firstChild;if(!n||n.nodeType!==3)return false;var t=n.data.replace(/\u200b+$/,""),L=t.length;if(L<4)return false;var r=D.createRange();r.setStart(n,L-1);r.setEnd(n,L);var a=r.getBoundingClientRect();var b=0;for(var i=L-1;i>=0;i--){r.setStart(n,i);r.setEnd(n,i+1);var q=r.getBoundingClientRect();if(q.height&&q.top<a.top-2){b=L-1-i;break}}return b>0&&b<=2}
  /* 12/22 21:50 重さの点検：1行ごとに「書く→量る」をくり返し、開店一覧で押すと0.3秒止まっていた → 全部の行をまとめて書き、まとめて量る（決まりは同じ） */
  var ST=[[-.02,1],[-.04,.96],[-.05,.92]];function fitAll(L){L.forEach(function(e){e.dataset.k9=1;wb(e)});for(var i=0;i<=ST.length;i++){L=L.filter(lastDrop);if(!L.length)return;L.forEach(function(e){if(i<ST.length){e.style.letterSpacing=ST[i][0]+"em";e.style.fontSize=ST[i][1]===1?"":(ST[i][1]*100)+"%"}else{e.style.letterSpacing="";e.style.fontSize=""}})}}
  var Q=".krw .ktx>b,.nxmgc>b,.kch summary .ktx>b",tm=0;function run(){tm=0;fitAll([].filter.call(D.querySelectorAll(Q),function(e){return !e.dataset.k9&&e.offsetParent}))}
  function later(){if(!tm)tm=setTimeout(run,120)}new MutationObserver(later).observe(D.documentElement,{childList:true,subtree:true});addEventListener("load",later);later()})();
/* 1/2 お店の写真の所に横長のロゴ（10000×2883 など）が来ると、まん中だけ大きく切れて「k」と出ていた → 横長の絵は切らずに全部見せる */
(function(){function f(i){if(i&&i.tagName==="IMG"&&i.closest(".kph,.sp-ph")&&i.naturalWidth>i.naturalHeight*2){i.style.aspectRatio="auto";i.style.height="auto";i.style.objectFit="contain";i.style.background="#fff";i.style.padding="18px"}}
  document.addEventListener("load",function(e){f(e.target)},true);document.querySelectorAll(".kph img,.sp-ph img").forEach(function(i){if(i.complete)f(i)})})();
