var TNK={ka:new RegExp("^/(okaimono|nesage|otoku|furusato|kau|kaimawari|tanka|hatsuuri|cake|present)"),od:new RegExp("^/(o\\/|odekake|illumination|koyo|ima|tomari|hatsumode|christmas|toshikoshi|kawaru|setsubun|ebisu|ume|ichigo|hina|tondo|dezome|tenrankai|yuki|valentine|tokubetsu)"),ie:new RegExp("^/(nenmatsu|machi|jikka|kaitai|chika|uru|ikura|moushikomi|gyosha|sagasu|shindan|akiya|fudosan|koe|ranking|townnotes|ie\\b)")};/*KBN 自動：kbn.json から。手で直さない*/
/* 11/19 owner「他ページもぜんぶ変えれたら」→ 新しい土台で作り直していないページ（街・実家・解体・地価・売る・申し込み・おでかけ1件 …）に、
   新しい土台と同じ 頭（ロゴ・昼夜スイッチ）・大きい題が上の帯に収まる動き・下のバー＋MENU・本物の夜空 をかぶせる。
   読み込みは functions/_middleware.js が <head> に入れる（html.sk）。見た目は skin.css（build.py が shin.css から作る＋skin.tail.css）。 */
/* 11/27 近未来の見本 ?mihon=3（この端末で覚える・?mihon=0 で外す）→ mirai.js。カードが開く動きは来たページの最初の絵より前に決める必要があるので、ここで先に入れる */
try{(function(){var q=location.search.match(/[?&]mihon=([03])\b/);if(q)q[1]==="3"?localStorage.setItem("tn_mirai","1"):localStorage.removeItem("tn_mirai");if(localStorage.getItem("tn_mirai")!=="1"||window.__mrl)return;window.__mrl=1;var D=document,st=D.createElement("style");st.textContent="@view-transition{navigation:auto}::view-transition-group(*){animation-duration:.42s;animation-timing-function:cubic-bezier(.2,.8,.2,1)}::view-transition-old(root){animation:mr-out .28s ease both}::view-transition-new(root){animation:mr-in .36s cubic-bezier(.2,.8,.2,1) both}::view-transition-old(mrhero),::view-transition-new(mrhero){height:100%;object-fit:cover}@keyframes mr-out{to{opacity:0;transform:scale(.985)}}@keyframes mr-in{from{opacity:0;transform:translateY(10px)}}@media (prefers-reduced-motion:reduce){::view-transition-group(*),::view-transition-old(*),::view-transition-new(*){animation:none!important}}";D.head.appendChild(st);addEventListener("pagereveal",function(e){var s="";try{s=sessionStorage.getItem("mr_vt")||"";sessionStorage.removeItem("mr_vt")}catch(x){}if(!e.viewTransition||!s)return;var t=s.split("/").pop().split("?")[0],x=D.querySelectorAll("img"),h=null,i;for(i=0;i<x.length;i++)if(t&&(x[i].currentSrc||x[i].getAttribute("src")||"").indexOf(t)>=0){h=x[i];break}if(!h)for(i=0;i<x.length;i++)if(x[i].getAttribute("fetchpriority")==="high"){h=x[i];break}if(h){h.style.viewTransitionName="mrhero";e.viewTransition.finished.then(function(){h.style.viewTransitionName=""})}});var m=D.createElement("script");m.src="/shin/mirai.js?v=2";m.defer=true;D.head.appendChild(m)})()}catch(e){}
/* 12/1 見本 ?mihon=4（季節の空・いまここ・バーにホーム）を街のページなど shin.js の無いページにも → sora.js */
/* 12/1 23:45 owner「本番は？」→ 季節の空を全員のふだんの形に（tn_sora2・"0" の時だけ外す）。?mihon=0 で前の形・?mihon=4 で戻す */
try{(function(){var q=location.search.match(/[?&]mihon=([04])\b/),v=null;try{if(q)localStorage.setItem("tn_sora2",q[1]==="4"?"1":"0");v=localStorage.getItem("tn_sora2")}catch(e){}var H=document.documentElement;if(v==="0"){H.classList.add("nosora");return}if(window.__sorl)return;if(/^\/(o|kaiten)\/[\w-]+(\.html)?$/.test(location.pathname))H.classList.add("svr",/^\/o\//.test(location.pathname)?"svo":"svk");addEventListener("load",function(){setTimeout(function(){if(!document.querySelector(".soh"))H.classList.add("nosora")},3000)});window.__sorl=1;var s=document.createElement("script");s.src="/shin/sora.js?v=72";document.head.appendChild(s)})()}catch(e){}
(function(){
"use strict";
if(window.__sk)return;window.__sk=1;
/* 11/20 owner「いいと思う」：分野ごとの色の線（iro）をふだんの見た目に。?iro=0 で外せる（この端末で覚える） */
try{var _q=location.search.match(/[?&]iro=([01])/);if(_q)localStorage.setItem("tn_iro",_q[1]);if(localStorage.getItem("tn_iro")!=="0"){var _p=location.pathname,_n=_p.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,""),_f=/^\/(shin\/cover\d?)?$|^\/index/.test(_p)?"top":/kaiten/.test(_p)?"kai":(TNK.ka.test(_n)||/okaimono|furusato|nesage|otoku|tanka|kaimawari|shin\/kau/.test(_p))?"kau":(TNK.ie.test(_n)||/fudosan|ikura|uru|ranking|machi|jikka|chika|akiya|kaitai|sagasu|moushikomi|gyosha|koe|shin\/ie/.test(_p))?"ie":"od";document.documentElement.classList.add("iro");document.documentElement.setAttribute("data-f",_f)}}catch(e){}
/* 11/19 owner「文字列おかしい」：日本語の見出し・文を意味の切れ目でだけ折り返す（BudouX） */
(function(){var s=document.createElement("script");s.src="/shin/bx.js?v=11";s.defer=true;document.head.appendChild(s)})();
var H=document.documentElement,P=window.TN_P||location.pathname,RM=matchMedia("(prefers-reduced-motion:reduce)").matches;
/* 11/20 19:20 見た目の見本 ?look=a|b|c（この端末で覚える・?look=0 で外す）→ look.css・look.js */
try{if(localStorage.getItem("tn_ty2")!=="0"&&!/[?&]ty=0/.test(location.search))document.documentElement.classList.add("lk-t1")}catch(e){}try{var _lk=location.search.match(/[?&]look=([abcdef0])/);if(_lk)localStorage.setItem("tn_lk2",_lk[1]);var _lv=localStorage.getItem("tn_lk2")||"f";if(_lv&&_lv!=="0"&&!document.getElementById("lkcss")){document.documentElement.classList.add("lk","lk-"+_lv);if(_lv==="d"||_lv==="e"||_lv==="f")document.documentElement.classList.add("lk-a","lk-d");if(_lv==="f")document.documentElement.classList.add("lk-e");var _l=document.createElement("link");_l.rel="stylesheet";_l.href="/shin/look.css?v=46";document.head.appendChild(_l);var _s=document.createElement("script");_s.src="/shin/look.js?v=42";_s.defer=true;document.head.appendChild(_s)}}catch(e){}
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return [].slice.call((r||document).querySelectorAll(s))};
var IC={now:'<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
 we:'<svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/></svg>',
 map:'<svg viewBox="0 0 24 24"><path d="M12 21s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z"/><circle cx="12" cy="11" r="2.2"/></svg>',
 inn:'<svg viewBox="0 0 24 24"><path d="M4 11l8-6 8 6v9H4z"/><path d="M10 20v-5h4v5"/></svg>',
 find:'<svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/></svg>',
 rank:'<svg viewBox="0 0 24 24"><path d="M5 20V11M12 20V5M19 20v-6"/></svg>',
 sell:'<svg viewBox="0 0 24 24"><path d="M3 12l9-8 9 8"/><path d="M6 10v10h12V10"/><path d="M10 15h4"/></svg>',
 yen:'<svg viewBox="0 0 24 24"><path d="M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.6 8.6a1.2 1.2 0 0 1 0 1.7l-7 7a1.2 1.2 0 0 1-1.7 0z"/><circle cx="8" cy="8" r="1.6"/></svg>',
 down:'<svg viewBox="0 0 24 24"><path d="M4 6l6 6 4-4 6 7"/><path d="M15 15h5v-5"/></svg>',
 buy:'<svg viewBox="0 0 24 24"><path d="M4 7h16l-1.5 11.5a2 2 0 0 1-2 1.5H7.5a2 2 0 0 1-2-1.5z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg>'};
/* ページの分野ごとの下のバーと MENU（11/19 owner「MENU はそのページの分野だけ」） */
var FUD={nav:[["街をさがす","find","/fudosan-list"],["地価ランキング","rank","/chika-kansai"],["売りたい","sell","/uru"],["いくら？","yen","/ikura"]],
  k:"Home & Land",menu:[["家と土地の相場","/fudosan-list"],["地価ランキング","/chika-kansai"],["家を売る前に","/uru"],["いくらで売れる？","/ikura"],["実家・空き家","/jikka/"],["解体の費用と補助金","/kaitai"],["年末年始のごみ・役所","/nenmatsu"]],
  rel:[["おでかけ","/odekake"],["おかいもの","/okaimono"],["開店・閉店","/kaiten"],["トップへ","/"]]};
var ODE={nav:[["開催中","now","/odekake"],["今週末","we","/odekake?w=we"],["いまから","map","/ima"],["イルミ","now","/illumination"]],
  k:"Odekake",menu:[["関西おでかけ","/odekake"],["イルミネーション","/illumination"],["いまから行ける","/ima"],["初詣","/hatsumode"],["クリスマス","/christmas"],["除夜の鐘・年越し","/toshikoshi"]],
  rel:[["家と土地","/fudosan-list"],["おかいもの","/okaimono"],["開店・閉店","/kaiten"],["トップへ","/"]]};
var KAI={nav:[["これから","now","/kaiten?w=soon"],["開いた","we","/kaiten?w=done"],["閉まる","down","/kaiten?w=close"],["おでかけ","map","/odekake"]],
  k:"New Shops",menu:[["関西の開店・閉店","/kaiten"]],rel:[["おでかけ","/odekake"],["家と土地","/fudosan-list"],["おかいもの","/okaimono"],["トップへ","/"]]};
var TOP={nav:[["おでかけ","now","/odekake"],["家と土地","find","/fudosan-list"],["おかいもの","yen","/okaimono"],["開店閉店","buy","/kaiten"]],
  k:"Town Note",menu:[["トップ","/"],["関西のおでかけ","/odekake"],["家と土地の相場","/fudosan-list"],["日用品の値段くらべ","/okaimono"],["開店・閉店","/kaiten"]],rel:[]};
/* 関東（kanto.townnote.app）も同じ物を読む。関東にあるページだけを出す */
var KT=/kanto|lifenote|life-note|usagi-life/.test(location.hostname);
if(KT){FUD.menu[1]=["地価ランキング","/chika-kanto"];FUD.nav[1]=["地価ランキング","rank","/chika-kanto"];ODE.menu[0]=["関東おでかけ","/odekake"];KAI.menu=[["関東の開店・閉店","/kaiten"]];TOP.menu[1]=["関東のおでかけ","/odekake"];}
var BR=KT?"LIFE NOTE":"TOWN NOTE",LG=KT?["/logo-s.png","/logo-s-night.png"]:["/assets/logo-s.png?v=2","/assets/logo-s-night.png"];
var OKA={nav:[["品物","find","/okaimono"],["セール","down","/kaimawari"],["初売り","yen","/hatsuuri"],["ふるさと納税","buy","/furusato"]],
  k:"Shopping",menu:[["日用品の値段くらべ","/okaimono"],["セール","/kaimawari"],["ふるさと納税","/furusato"],["初売り・福袋","/hatsuuri"]],rel:[["おでかけ","/odekake"],["家と土地","/fudosan-list"],["開店・閉店","/kaiten"],["トップへ","/"]]};
/* MENU の中身は tools/shin/build.py の MENUS と同じ（build が下の1行を書き直す）。季節のページは季節の間だけ。関東に無いページは出さない */
var MNU={"m":{"Odekake":[["関西おでかけ","/odekake"],["イルミネーション","/illumination"],["紅葉","/koyo"],["いまから行ける","/ima"],["泊まり","/tomari"],["初詣","/hatsumode"],["クリスマス","/christmas"],["ケーキ予約の締切","/cake"],["除夜の鐘・年越し","/toshikoshi"],["節分・豆まき","/setsubun"],["十日えびす","/ebisu"],["どんど焼き","/tondo"],["出初式","/dezome"],["梅まつり","/ume"],["いちご狩り","/ichigo"],["ひなまつり","/hina"],["展覧会","/tenrankai"],["スケート・雪あそび","/yuki"],["バレンタイン","/valentine"],["冬の特別公開","/tokubetsu"]],"Home & Land":[["家と土地の相場","/fudosan-list"],["地価ランキング","/chika-kansai"],["まちランキング","/ranking"],["家を売る前に","/uru"],["いくらで売れる？","/ikura"],["実家・空き家","/jikka/"],["解体の費用と補助金","/kaitai"],["年末年始のごみ・役所","/nenmatsu"]],"Shopping":[["日用品の値段くらべ","/okaimono"],["本当に安い？","/nesage"],["お得な物","/otoku"],["ふるさと納税","/furusato"],["プレゼント","/present"],["初売り・福袋","/hatsuuri"]],"New Shops":[["関西の開店・閉店","/kaiten"],["あの工事、何ができる？","/kaiten/kouji"]]},"k":{"/koyo":["09-01","12-31"],"/christmas":["11-01","12-25"],"/cake":["10-01","12-25"],"/toshikoshi":["11-15","01-01"],"/hatsumode":["11-15","01-20"],"/hatsuuri":["11-01","01-07"],"/nenmatsu":["11-15","01-07"],"/illumination":["10-15","03-31"],"/ebisu":["12-20","01-12"],"/tondo":["12-28","01-23"],"/dezome":["12-28","01-17"],"/setsubun":["12-20","02-03"],"/ume":["12-20","03-31"],"/ichigo":["12-01","05-31"],"/hina":["01-10","04-05"],"/yuki":["12-01","03-31"],"/valentine":["01-05","02-14"],"/tokubetsu":["12-20","03-31"]}};
(function(){if(!MNU.m)return;var d=new Date(Date.now()+9*36e5).toISOString().slice(5,10),f=function(k){return MNU.m[k].filter(function(x){if(KT&&/^\/(ebisu|tokubetsu)$/.test(x[1]))return false;var q=MNU.k[x[1]];return !q||(q[0]<=q[1]?d>=q[0]&&d<=q[1]:d>=q[0]||d<=q[1])}).map(function(x){return KT?[x[0].replace("関西","関東"),x[1].replace("-kansai","-kanto")]:x})};
 FUD.menu=f("Home & Land");ODE.menu=f("Odekake");KAI.menu=f("New Shops");OKA.menu=f("Shopping")})();
var C=TNK.ka.test(P)?OKA:TNK.od.test(P)?ODE:/^\/kaiten/.test(P)?KAI:TNK.ie.test(P)?FUD:TOP;
var here=function(u){return u.split("?")[0]===P.replace(/\.html$/,"")};
/* 11/20 owner「不動産・実家・空き家 ごっちゃになる・バラバラすぎる 整理して」：家と土地のページを3つの目的に分ける。
   上＝3つの目的の切りかえ（街の相場／売る・買う／実家・空き家）、下のバー＝今の目的のページだけ、MENU＝3つの見出しで全部。
   関西・関東とも同じ物（11/23 関東にもまちランキング。相談は 11/10 から関東も同じ）。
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
var IEO=C===FUD?ieOrg(P,KT):null;
if(IEO){C={nav:IEO.nav.map(function(x){return [x.t,x.ic,x.href,x.svg,x.cur]}),k:FUD.k,menu:IEO.menu.map(function(m){return m.length>2||m[1]==="#"?m:[m[0],m[1],0]}),rel:FUD.rel};H.classList.add("ieo")}
/* 11/21 見本 ?kn=1（shin.js と同じ）：下のバーはどのページでも4つの部屋。MENU は今の部屋のページだけ */
var KN=0;try{var _kq=location.search.match(/[?&]kn=([01])/);if(_kq)localStorage.setItem("tn_kn2",_kq[1]);KN=localStorage.getItem("tn_kn2")!=="0"}catch(e){}
if(KN){H.classList.add("lk-kn");var _rm=TNK.ka.test(P)?2:TNK.od.test(P)?0:/^\/kaiten/.test(P)?3:TNK.ie.test(P)?1:-1;C={nav:TOP.nav.map(function(x,j){return [x[0],["map","inn","yen","buy"][j],x[2],0,j===_rm]}),k:C.k,menu:C.menu,rel:[["トップへ","/"]]}}
/* 11/21 見本 ?kn=1：1件ページの「公式ページで最新の情報を見る」が地図と長い文の下にあった → 日程・時間・料金のすぐ下へ */
/* 11/22 kn：解体の「補助がある市」の長い説明（市ごとの箱）はたたむ。市の丸ボタンはそのまま */
if(KN)(function(){var f=function(){var hs=document.querySelectorAll(".kt-hj");if(hs.length<4||document.querySelector(".kthd"))return;var d=document.createElement("details");d.className="kthd";d.innerHTML='<summary>市ごとの補助の中身を見る（'+hs.length+'市）</summary>';hs[0].parentNode.insertBefore(d,hs[0]);for(var i=0;i<hs.length;i++)d.appendChild(hs[i])};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",f);else f()})();
/* 11/22 MENU の一番下に SNS（見本 kn） */
var _K2=/kanto|lifenote|life-note|usagi-life/.test(location.hostname),_SN=_K2?[["Instagram","https://www.instagram.com/usagichan_ai_si/"],["Threads","https://www.threads.com/@usagichan_ai_si"],["X","https://x.com/ai_usagichan"]]:[["Instagram","https://www.instagram.com/fudousan_ai_si/"],["Threads","https://www.threads.com/@fudousan_ai_si"],["X","https://x.com/fudosan_ai_si"]],
 _SI={Instagram:'<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r=".9" fill="currentColor" stroke="none"/>',Threads:'<path d="M16.6 11.3c2.2.9 3.2 2.7 2.6 4.8-.8 2.9-3.9 4.4-7.1 4.2-4.3-.3-7-3.3-7-8.3s2.8-8.1 7.2-8.3c3.5-.1 6 1.6 7 4.7"/><path d="M16.6 11.3c-.4 3.4-2.3 4.8-4.5 4.7-1.7-.1-2.9-1.1-2.8-2.6.1-1.7 1.8-2.6 4.1-2.5 1.1 0 2.2.2 3.2.4"/>',X:'<path d="M4 4l16 16M20 4L4 20"/>'},
 _SNH='<div class="mnsn">'+_SN.map(function(x){return '<a href="'+x[1]+'" target="_blank" rel="noopener">'+x[0]+'</a>'}).join("")+'</div>';
if(KN&&/^\/o\//.test(P))(function(){var mv=function(){var a=document.querySelector(".act"),bg=document.querySelector(".big");if(a&&bg&&bg.parentNode)bg.parentNode.insertBefore(a,bg.nextSibling);if(a&&!a.querySelector(".snd")){var sb=document.createElement("button");sb.type="button";sb.className="snd";sb.textContent="友だちに送る";sb.addEventListener("click",function(){var h=document.querySelector("h1"),t=(h?h.textContent.trim()+"｜":"")+document.title,u=location.href.split("?")[0];try{if(navigator.share){navigator.share({title:t,url:u});return}}catch(_){}try{navigator.clipboard.writeText(u);sb.textContent="リンクを写しました"}catch(_){}});a.appendChild(sb)}};if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mv);else mv()})();

/* 11/20 owner「他社とも比べて勝つ」：ほかの相場サイト（GMO・東急リバブル・ダイヤモンド・トチノカチ・三菱地所）は
   ①件数が少なくても平均だけを大きく出す ②近くの街と並べて比べられない ③自分の家の目安へすぐ行けない。
   → 街のページ（値段と地価）に「近くの街とくらべる」（近い6つ・切りかえ・件数・少ない時の印）と「うちの家はいくら？」を足す（見本 ?seiri=1） */
function cmpTowns(M,id,k){var me=M.t[id];if(!me||!me[3]||!me[3][8])return;var xy=me[3][8];
  var esc=function(x){return String(x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
  var man=function(v){v=Math.round(v);return v>=10000?Math.floor(v/10000)+"億"+(v%10000?(v%10000).toLocaleString()+"万":""):v.toLocaleString()+"万"};
  var pc=function(v){return (v>0?"+":"")+v.toFixed(1)+"%"};
  var L=Object.keys(M.t).filter(function(i){var v=M.t[i][3];return v&&v[8]}).map(function(i){var v=M.t[i][3];return {id:i,n:M.t[i][0],v:v,d:i===id?-1:Math.hypot(v[8][0]-xy[0],v[8][1]-xy[1])}}).sort(function(a,b){return a.d-b.d}).slice(0,6);
  var hasM=L.some(function(x){return x.v[4]&&x.v[4][0]});
  var K=[["地価の動き",function(v){return v[1]},pc,"住宅地の地価・1年"]];
  var enough=function(f){return L.filter(function(x){return f(x.v)!=null}).length>=3};
  if(hasM)K.push(["マンション",function(v){return v[4]&&v[4][0]?v[4][1]:null},function(x){return man(x)+"円"},"中古マンションが売れた平均・2025年度",4],["一戸建て",function(v){return v[5]&&v[5][0]?v[5][1]:null},function(x){return man(x)+"円"},"中古一戸建てが売れた平均・2025年度",5]);
  else K.push(["人口の動き",function(v){return v[6]},pc,"人口・5年"],["空き家",function(v){return v[7]},function(x){return x.toFixed(1)+"%"},"空き家の割合・2023年"]);
  K=K.filter(function(q){return enough(q[1])});if(!K.length)return;
  var sec=document.createElement("section");sec.className="cmpt";sec.setAttribute("aria-label","近くの街とくらべる");
  var draw=function(j){var q=K[j],vals=L.map(function(x){return q[1](x.v)}),mx=Math.max.apply(null,vals.filter(function(x){return x!=null}).map(Math.abs).concat([0.0001]));
    sec.innerHTML='<h2 class="cmpt-h">近くの街とくらべる</h2><div class="cmpt-k" role="tablist">'+K.map(function(x,i){return '<button role="tab" aria-selected="'+(i===j)+'"'+(i===j?' class="on"':'')+' data-j="'+i+'">'+x[0]+'</button>'}).join("")+'</div>'+
     '<p class="cmpt-s">'+q[3]+(q[4]?'。（ ）は売れた件数。10件より少ない街は目安だけです':'')+'</p><ol class="cmpt-l">'+L.map(function(x,i){var val=vals[i],c=q[4]&&x.v[q[4]]?x.v[q[4]][0]:null,w=val==null?0:Math.max(.04,Math.abs(val)/mx);
      return '<li'+(x.id===id?' class="me"':'')+'><a href="/machi/'+x.id+'"><span class="n">'+esc(x.n)+(x.id===id?'<em>この街</em>':'')+'</span><b>'+(val==null?'—':q[2](val))+(c!=null?'<small>（'+c+'件）</small>':'')+(c!=null&&c<10?'<u>少ない</u>':'')+'</b><i class="bar"><i style="width:'+(w*100).toFixed(1)+'%"'+(val<0?' class="neg"':'')+'></i></i></a></li>'}).join("")+'</ol>'+
     '<a class="cmpt-go" href="/ikura?machi='+id+'"><b>この街で、うちの家はいくら？</b><small>種類と広さから30秒で目安（その場で出ます）</small><i>›</i></a>';
    [].forEach.call(sec.querySelectorAll(".cmpt-k button"),function(b){b.onclick=function(){draw(+b.dataset.j)}})};
  draw(0);
  var at=document.getElementById("itt")||document.querySelector(".faq");if(at)at.parentNode.insertBefore(sec,at);else return;
  /* 件数が少ない平均に印（ほかのサイトは件数を出さないか、少なくても平均だけ大きく出す） */
  [].forEach.call(document.querySelectorAll(".sold .vs"),function(e){var m=e.textContent.match(/^(\d+)件の平均/);if(m&&+m[1]<10&&!e.querySelector("u"))e.insertAdjacentHTML("beforeend",'<u class="cmpt-few">件数が少ないので目安だけ</u>')});
}
function build(){
  if(H.classList.contains("night"))H.classList.add("nt");
  var n=H.classList.contains("nt");
  var top=document.createElement("div");top.className="skc";
  top.innerHTML='<div class="wrap"><header class="top"><a class="brand" href="/" aria-label="トップへ"><img id="logo" src="'+(LG[0])+'" alt="'+BR+'"><b>'+BR+'</b></a>'+
   '<button class="tg" id="tg" role="switch" aria-checked="'+n+'" aria-label="夜の画面にする"><i class="kn"></i><span class="su"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"/><path class="sp" d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/></svg></span><span class="mo"><svg viewBox="0 0 24 24"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg></span></button></header>'+(IEO?IEO.seg:'')+'</div>';
  document.body.insertBefore(top,document.body.firstChild);
  /* 11/20 owner「同じ街の相場・実家・解体を1つにまとめる」：街のページ（/machi/・/jikka/・/kaitai-市）の上は、その街の3つのタブ（値段と地価／実家・空き家／解体・片付け）。表は /shin/machi.json（tools/shin/machimap.py） */
  if(IEO)(function(){var tm=P.match(/^\/(machi|jikka)\/([a-z]+-\d+)/),km=P.match(/^\/kaitai-(?!ranking)([a-z]+)/);if(!tm&&!km)return;
    top.querySelector(".wrap").insertAdjacentHTML("beforeend",'<nav class="topsg toptw" aria-hidden="true"><div class="topsg-b"></div></nav>');
    var o0=top.querySelector(".topsg"),show=function(){if(o0&&o0.parentNode)o0.parentNode.removeChild(o0)};if(o0)o0.style.visibility="hidden";
    var last="";try{last=sessionStorage.getItem("tn_machi")||"";if(tm)sessionStorage.setItem("tn_machi",tm[2])}catch(e){}
    fetch("/shin/machi.json").then(function(r){return r.json()}).then(function(M){var id,nm,k,cur;
      if(tm){id=tm[2];var t=M.t[id];if(!t)return show();nm=t[0];k=t[2];cur=tm[1]==="machi"?0:1}
      else{k=km[1];var c=M.k[k];if(!c)return show();cur=2;id=c[1].indexOf(last)>=0?last:(c[1].length===1?c[1][0]:"");nm=id?M.t[id][0]:c[0]}
      var t2=id?M.t[id]:null,u=[id?"/machi/"+id:"/fudosan-list?q="+encodeURIComponent(nm),t2&&t2[1]?"/jikka/"+id:"/jikka/",k?"/kaitai-"+k:"/kaitai"];
      var L=["値段と地価","実家・空き家",k?"解体の補助金":"解体・片付け"];
      var h='<nav class="topsg toptw" aria-label="'+nm+'のページ"><div class="topsg-k">'+nm+'</div><div class="topsg-b">'+L.map(function(x,i){return '<a href="'+u[i]+'"'+(i===cur?' class="on" aria-current="page"':'')+'>'+x+'</a>'}).join("")+'</div></nav>';
      var o=top.querySelector(".topsg");if(o)o.outerHTML=h;if(tm&&tm[1]==="machi")cmpTowns(M,id,k)}).catch(show)})();
  var sk=document.createElement("div");sk.className="skc";sk.id="sk";
  sk.innerHTML='<div id="sky" aria-hidden="true"><canvas id="stars"></canvas></div>'+
   '<nav class="nav" id="nav" aria-label="すぐ移動">'+C.nav.map(function(x){return '<a href="'+x[2]+'"'+((x.length>4?x[4]:here(x[2]))?' class="cur" aria-current="page"':'')+'>'+(x[3]||IC[x[1]])+'<span>'+x[0]+'</span></a>'}).join("")+'<button class="mn" id="mnb" aria-label="メニュー"><em></em><span>MENU</span></button></nav>'+
   '<div class="mu" id="mu"><div class="bk"></div><div class="pn"><div class="k">'+C.k+'</div><ol>'+(function(){var k=0;return C.menu.map(function(m){if(m[1]==="#")return '<li class="mg">'+m[0]+'</li>';k++;return '<li><a href="'+m[1]+'"'+((m.length>2?m[2]:here(m[1]))?' class="here"':'')+' style="transition-delay:'+(60+k*30)+'ms"><small>'+(k<10?'0':'')+k+'</small>'+m[0]+'</a></li>'}).join("")})()+
   '</ol><div class="rel">'+C.rel.map(function(r){return '<a href="'+r[1]+'">'+r[0]+'</a>'}).join("")+'</div>'+(KN?_SNH:'')+'</div></div>';
  document.body.appendChild(sk);
  /* 下のバー：下へ流す間だけ隠れ、止めたら戻る */
  var nav=$("#nav"),ly=scrollY,nvT;
  addEventListener("scroll",function(){var y=scrollY;/* 12/20 19:52 owner「バー動かした時微妙な位置おる」：下へ進むとメニューを沈める動きが iPhone で途中に止まった → 沈めない（いつも同じ位置） */nav.classList.remove("hide");ly=y},{passive:true});
  nav.addEventListener("click",function(e){var c=e.target.closest("a.cur");if(c&&c.pathname===location.pathname){e.preventDefault();scrollTo({top:0,behavior:RM?"auto":"smooth"})}});
  nav.addEventListener("pointerdown",function(e){var b=e.target.closest("a,button");if(!b)return;b.classList.remove("tap");void b.offsetWidth;b.classList.add("tap")});
  /* 11/20 子のページ（1件・府県・ランキングなど）は親の行に印 */(function(){if(document.querySelector(".mu li a.here"))return;var P0=location.pathname.replace(/\.html$/,""),b=null,bl=0;Array.prototype.forEach.call(document.querySelectorAll(".mu li a"),function(a){var u=a.getAttribute("href");if(!u||u.charAt(0)!=="/"||u==="/")return;var v=u.replace(/\/$/,"");if(P0.indexOf(v)===0&&v.length>bl){b=a;bl=v.length}});if(!b&&/^\/o\//.test(P0))b=document.querySelector('.mu li a[href="/odekake"]');if(b)b.classList.add("here")})();/* 11/20 owner「メニューを触ろうとすると後ろが反応する」：開いている間は後ろのページを動かさない */var mu=$("#mu"),mo=function(o){var was=mu.classList.contains("op");mu.classList.toggle("op",o);document.documentElement.style.overflow=document.body.style.overflow=o?"hidden":"";/* 12/22 UIUX C-1：開いても指（フォーカス）が MENU ボタンに残り、開いているかも伝えていなかった → 開いたら中の最初のリンクへ・閉じたら MENU ボタンへ戻す */try{var bt=$("#mnb"),pn=$(".pn",mu);if(bt)bt.setAttribute("aria-expanded",o?"true":"false");if(pn){pn.setAttribute("role","dialog");pn.setAttribute("aria-modal","true");pn.setAttribute("aria-label","メニュー")}if(o&&!was){var f=$("a,button",pn);if(f)f.focus({preventScroll:true})}else if(!o&&was&&bt)bt.focus({preventScroll:true})}catch(e){}};$("#mnb").onclick=function(){mo(true)};$(".bk",mu).onclick=function(){mo(false)};mu.addEventListener("touchmove",function(e){var p=$(".pn",mu);if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight+1)e.preventDefault()},{passive:false});mu.addEventListener("wheel",function(e){var p=$(".pn",mu);if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight+1)e.preventDefault()},{passive:false});addEventListener("keydown",function(e){if(e.key==="Escape"&&mu.classList.contains("op"))mo(false)});addEventListener("pageshow",function(){mo(false)});
  /* 大きい題 → 上の細い帯 */
  var h=$(".head h1,.s3h h1,.wrap h1");if(h){var tb=document.createElement("button");tb.id="tb";tb.className="sk-tb";tb.setAttribute("aria-label","一番上へ");
    tb.textContent=(h.childNodes[0]&&h.childNodes[0].nodeType===3?h.childNodes[0].textContent:h.textContent).trim();sk.appendChild(tb);
    tb.onclick=function(){scrollTo({top:0,behavior:RM?"auto":"smooth"})};var q=0,on=false;
    var f=function(){q=0;var r=h.getBoundingClientRect(),o=r.bottom<46;if(o!==on){on=o;tb.classList.toggle("on",o);H.classList.toggle("tbon",o)}};
    addEventListener("scroll",function(){if(!q)q=requestAnimationFrame(f)},{passive:true});f()}
  /* 昼夜：今までの夜（night.js）と新しい夜空を一緒に切り替える */
  $("#tg").addEventListener("click",function(){var n=!H.classList.contains("nt");
    var go=function(){H.classList.toggle("nt",n);try{if(window.usagiTheme)usagiTheme.set(n?"night":"day");else{/* 1/2 押した直後だけ画面が反転して読めなかった（読み直すと直る） → 前の夜（反転）の印は付けない */H.classList.remove("night");localStorage.setItem("usagi_theme",n?"night":"day")}}catch(e){}
      $("#logo").src=LG[0];$("#tg").setAttribute("aria-checked",n?"true":"false");var m=$('meta[name="theme-color"]');if(m)m.content=n?"#0A0E18":"#FFFFFF";if(n){stars();shoot()}};
    if(!document.startViewTransition||RM||document.hidden){go();return}
    var kr=$("#tg .kn").getBoundingClientRect(),x=kr.left+kr.width/2+(n?34:-34),y=kr.top+kr.height/2,r=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));H.classList.add("vtt");
    var t=document.startViewTransition(go);t.ready.then(function(){H.animate({clipPath:["circle(0px at "+x+"px "+y+"px)","circle("+r+"px at "+x+"px "+y+"px)"]},{duration:760,easing:"cubic-bezier(.4,0,.2,1)",pseudoElement:"::view-transition-new(root)"})}).catch(function(){});
    t.finished.then(function(){H.classList.remove("vtt")},function(){H.classList.remove("vtt")})});
  if(n){stars();shoot()}
  addEventListener("resize",function(){if(H.classList.contains("nt"))stars()});
}
/* 本物の空の決まりの夜空（shin.js と同じ・画面に貼り付く1枚） */
var SC=["255,255,255","255,255,255","255,255,255","235,242,255","210,225,255","255,246,228","255,232,200","255,214,170"],drawn="",seed=+new Date(Date.now()+9*36e5).toISOString().slice(0,10).replace(/-/g,"");
function stars(){var cv=$("#stars");if(!cv)return;var w=innerWidth,h=screen.height>innerHeight?Math.max(innerHeight,screen.height):innerHeight,dp=Math.min(2,devicePixelRatio||1);if(drawn===w+"x"+h)return;drawn=w+"x"+h;
  cv.width=w*dp;cv.height=h*dp;cv.style.height=h+"px";var c=cv.getContext("2d");c.scale(dp,dp);var r=seed,x,y,bb,rr,g,m;
  function rnd(){r=(r*16807)%2147483647;return r/2147483647}
  function band(y,x){return Math.exp(-Math.pow((x*.62-y+y*.5+w*.15)/(w*.32),2))}
  for(m=0;m<26;m++){x=rnd()*w;y=rnd()*h;bb=band(y,x);if(bb<.25)continue;rr=40+rnd()*110;g=c.createRadialGradient(x,y,0,x,y,rr);g.addColorStop(0,"rgba(190,200,235,"+(.035*bb).toFixed(3)+")");g.addColorStop(1,"rgba(190,200,235,0)");c.fillStyle=g;c.fillRect(x-rr,y-rr,rr*2,rr*2)}
  var n=Math.round(w*h/520);
  for(var i=0;i<n;i++){x=rnd()*w;y=rnd()*h;bb=band(y,x);if(rnd()>.35+bb*.65)continue;
    var mag=Math.pow(rnd(),3.2),sz=.22+mag*1.25,a=.18+mag*.8+rnd()*.12,col=SC[(rnd()*SC.length)|0];
    c.fillStyle="rgba("+col+","+Math.min(1,a).toFixed(3)+")";c.beginPath();c.arc(x,y,sz,0,7);c.fill();
    if(mag>.82){g=c.createRadialGradient(x,y,0,x,y,sz*6);g.addColorStop(0,"rgba("+col+",.28)");g.addColorStop(1,"rgba("+col+",0)");c.fillStyle=g;c.fillRect(x-sz*6,y-sz*6,sz*12,sz*12)}}
  $$("#sky .tw").forEach(function(e){e.parentNode.removeChild(e)});var sky=$("#sky");r=seed+7;
  for(i=0;i<Math.round(w*h/9000);i++){var e=document.createElement("i");e.className="tw";var big=rnd()>.8;
    e.style.cssText="left:"+(rnd()*w).toFixed(1)+"px;top:"+(rnd()*h).toFixed(1)+"px;--s:"+(big?2.4:1.5)+"px;--c:rgb("+SC[(rnd()*SC.length)|0]+");animation-duration:"+(2.5+rnd()*4).toFixed(2)+"s;animation-delay:-"+(rnd()*6).toFixed(2)+"s";sky.appendChild(e)}}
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
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",build);else build();
})();
