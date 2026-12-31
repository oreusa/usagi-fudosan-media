/* 新しいHP：家と土地。役目＝自分の街の家と土地がいくらか、すぐ分かる。こだわり＝数字が数え上がり、棒が伸びて比べられる。 */
(function(){
"use strict";
var S_=window.SHIN,$=S_.$,$$=S_.$$,esc=S_.esc,D=S_.data,RM=S_.RM;
var RG=S_.reg||{},RN=RG.n||"関西",PREF=RG.pref||["大阪","京都","兵庫","奈良","滋賀","和歌山"],PF=D.pfull||{"大阪":"大阪府","京都":"京都府","兵庫":"兵庫県","奈良":"奈良県","滋賀":"滋賀県","和歌山":"和歌山県"};
var PC=D.pc||{"大阪":"#D9775A","京都":"#9C7BB8","兵庫":"#4F86C6","奈良":"#5FA06A","滋賀":"#3FA3B5","和歌山":"#E09A3E"};
/* 12/4 owner「不動産・おかいもの・開店閉店はもっと使いやすくお洒落に・本気で工夫してやりかえろ」→ 新しい形（見本 ?nx=1・前の形 ?nx=0）。
   役目＝自分の街の値段がすぐ分かる。こだわり＝街の値段マップ（昼は瑠璃の濃さ・夜は街の灯り）。府県と並べ方の1組で、地図と一覧が一緒に動く */
var NX=(function(pg){var on=false;try{var m=location.search.match(/[?&]nx=([01])/);if(m)localStorage.setItem("tn_nx",m[1]);on=localStorage.getItem("tn_nx")!=="0"}catch(e){on=!/[?&]nx=0/.test(location.search)}
  if(on){var H=document.documentElement;H.classList.add("nx","nx-"+pg);if(!document.getElementById("nxcss")){var l=document.createElement("link");l.id="nxcss";l.rel="stylesheet";l.href="/shin/nx.css?v=14";document.head.appendChild(l)}}return on})("ie");
var TW=D.towns,PA=D.pa,BY={};TW.forEach(function(t,i){t.i=i;BY[t.id]=t});
/* toLocaleString は遅い（205の街で約60ms）→ 自前で3桁ごとに「,」 */function cm(n){return String(n).replace(/\B(?=(\d{3})+(?!\d))/g,",")}
function man(v){if(v==null)return "—";v=Math.round(v);return v>=10000?(Math.floor(v/10000)+"億"+(v%10000?cm(v%10000)+"万":"")):cm(v)+"万"}
function pct(v){return v==null?"—":(v>0?"+":"")+v.toFixed(1)+"%"}
function kana(s){return String(s||"").replace(/[ァ-ン]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96)}).replace(/\s/g,"")}
function wavg(f){var n=0,s=0;TW.forEach(function(t){var a=t[f];if(a){n+=a[0];s+=a[0]*a[1]}});return n?s/n:0}
var avM=wavg("m"),avH=wavg("h"),nUp=TW.filter(function(t){return t.r8>0}).length;

var SORT={up:["地価の上がり順",function(t){return t.r8},function(t){return pct(t.r8)},"住宅地 1年"],
 m:["マンションが高い順",function(t){return t.m&&t.m[1]},function(t){return t.m?man(t.m[1])+"円":"—"},"中古マンション平均"],
 h:["一戸建てが安い順",function(t){return t.h&&-t.h[1]},function(t){return t.h?man(t.h[1])+"円":"—"},"中古一戸建て平均"],
 pop:["人が増えた順",function(t){return t.pop&&t.pop[1]},function(t){return t.pop?pct(t.pop[1]):"—"},"人口 5年"]};if(!avM)delete SORT.m;if(!avH)delete SORT.h;
var Q=new URLSearchParams(location.search),S={p:Q.get("p")||"",o:Q.get("o")||"up",n:30};

/* 11/20 owner「パッと見で使いにくい」→ 家と土地の入口を1枚に。
   17:25 owner「何をするにもたどり着くには経由がいる」→ 3枚の扉（押すと次の入口）をやめ、行き先を全部ここに並べる＝どこへも1回で着く。 */
var HUB=document.documentElement.classList.contains("ieo")&&window.TN_IEG;
/* 18:27 owner「本気で見やすいと思う？」→ 19:07 owner「月が決めていいよ」→ ふだんの形に（?ie2=0 でこの端末だけ前の形）：
   ①探す欄が主役 ②色の枠6つをやめ、下のバーに無い行き先だけを細い線の一覧に（同じ物を2回並べない） ③字は 16/13px ④府県の帯の下の並べかえの帯をやめ、件数の横の「並べ方」1つに */
var V2=!!HUB;try{var _v=location.search.match(/[?&]ie2=([01])/);if(_v)localStorage.setItem("tn_ie2",_v[1]);V2=!!HUB&&localStorage.getItem("tn_ie2")!=="0"}catch(e){}
if(NX&&HUB)V2=true;if(V2)document.documentElement.classList.add("ie2");
var QI={tag:'<path d="M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.6 8.6a1.2 1.2 0 0 1 0 1.7l-7 7a1.2 1.2 0 0 1-1.7 0z"/><circle cx="8" cy="8" r="1.6"/>',note:'<path d="M6 3.5h10l3 3V20.5H6z"/><path d="M9 10h7M9 13.5h7M9 17h4"/>',chat:'<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9.5h8M8 12.5h5"/>',rank:'<path d="M5 20V11M12 20V5M19 20v-6"/>',key:'<circle cx="8" cy="15" r="4.2"/><path d="M11 12l8.5-8.5M16.5 6.5l2.5 2.5M14 9l2 2"/>',box:'<path d="M3.5 8l8.5-4 8.5 4v9l-8.5 4-8.5-4z"/><path d="M3.5 8l8.5 4 8.5-4M12 12v9"/>',calc:'<rect x="5" y="3" width="14" height="18" rx="2.5"/><path d="M8 7.5h8M8.5 12h0M12 12h0M15.5 12h0M8.5 16h0M12 16h0M15.5 16h0"/>'};
var QD={"/chika-kansai":"上がった街・下がった街","/chika-kanto":"上がった街・下がった街","/ikura":"30秒で目安・売る順番も","/sagasu":"予算で住める街","/moushikomi":"売却・査定・解体","/jikka/":"相続・診断・空き家の街","/kaitai":"広さ別の費用の目安と、市の補助金","/moushikomi?want=%E7%89%87%E4%BB%98%E3%81%91%E3%83%BB%E9%81%BA%E5%93%81%E6%95%B4%E7%90%86%E3%81%AE%E8%A6%8B%E7%A9%8D%E3%82%8A":"家財の片付けだけでも大丈夫です"};
var BAR=/^\/(fudosan-list|ikura|jikka\/|moushikomi)$/;
/* 11/21 見本 ?kn=1：下のバーが4つの部屋になるので、家と土地の行き先は全部この入口に。3つの目的の見出しの下に並べる（1回で着く・枝分かれなし） */
var KN=document.documentElement.classList.contains("lk-kn");
if(V2&&KN)var DOOR='<h2 class="qr-h">何をしますか？</h2>'+window.TN_IEG.map(function(g){var L=g.i.filter(function(x){return x[3]!=="/fudosan-list"});return L.length?'<p class="qr-g">'+esc(g.t)+'</p><nav class="qr" aria-label="'+esc(g.t)+'">'+L.map(function(x){return '<a href="'+x[3]+'"><svg viewBox="0 0 24 24">'+(QI[x[2]]||QI.rank)+'</svg><span><b>'+esc(x[0])+'</b><small>'+esc(QD[x[3]]||"")+'</small></span><i>›</i></a>'}).join("")+'</nav>':''}).join("")+
 '<h2 class="dq dq2">街の値段と地価</h2>';
else if(V2)var DOOR='<h2 class="qr-h">ほかに調べる</h2><nav class="qr" aria-label="ほかに調べる">'+[].concat.apply([],window.TN_IEG.map(function(g){return g.i})).filter(function(x){return !BAR.test(x[3])}).map(function(x){return '<a href="'+x[3]+'"><svg viewBox="0 0 24 24">'+(QI[x[2]]||"")+'</svg><span><b>'+esc(x[0])+'</b><small>'+esc(QD[x[3]]||"")+'</small></span><i>›</i></a>'}).join("")+'</nav>'+
 '<h2 class="dq dq2">街の値段と地価</h2>';
else var DOOR=HUB?'<nav class="qk" aria-label="家と土地のページ">'+[].concat.apply([],window.TN_IEG.map(function(g){return g.i})).filter(function(x){return !/^\/fudosan-list|want=/.test(x[3])}).map(function(x){return '<a href="'+x[3]+'"><b>'+esc(x[0])+'</b><small>'+esc(QD[x[3]]||"")+'</small></a>'}).join("")+'</nav>'+
 '<h2 class="dq dq2">街の値段と地価</h2>':'';
if(NX){var MT=[["up","地価の動き"]].concat(avM?[["m","マンション"],["h","一戸建て"]]:[]).concat(SORT.pop?[["pop","人の増減"]]:[]);
 S_.main.innerHTML='<div class="wrap nxw"><section class="hero"><h1 class="h1t">'+esc(RN+'の家と土地')+'</h1><p class="h1p">'+esc(TW.length+'の街の、実際に売れた値段と地価')+'</p>'+
 '<div class="fnd"><label class="fin">'+S_.IC.find+'<input id="q" type="search" placeholder="街の名前で探す（例：'+esc(D.ph||'吹田、すいた')+'）" autocomplete="off" enterkeyhint="search"></label>'+
 '<div class="sug" id="sug"></div><button class="geo" id="geo">'+S_.IC.map+'<span>いまいる場所の街を見る</span></button></div></section>'+
 '<div id="sent"></div><section class="nxp nxie"><div class="nxh"><h2>街の値段マップ</h2><small>押すと、その府県の街だけ</small></div>'+
 '<div class="bar nxbar" id="bar"><div class="seg" id="seg"></div></div>'+
 '<div class="nxmt" id="mt" role="tablist">'+MT.map(function(m){return '<button type="button" data-o="'+m[0]+'">'+m[1]+'</button>'}).join("")+'</div>'+
 '<div class="nxsp"><div class="nxpb" id="pb"></div>'+
 '<div class="nxside"><div class="nxlg" id="mlg"></div><div class="cnt"><h3 id="ch"></h3><small id="cs"></small></div><ol class="rk nxl" id="rk"></ol><div id="mr"></div></div></div></section>'+
 (window.TN_IEG?'<section class="nxp nxgo"><div class="nxh"><h2>家のこと、ほかに</h2></div><nav class="nxt" aria-label="家と土地のほかのページ">'+[].concat.apply([],window.TN_IEG.map(function(g){return g.i})).filter(function(x){return !/^\/fudosan-list/.test(x[3])}).map(function(x){return '<a href="'+x[3]+'"><svg viewBox="0 0 24 24">'+(QI[x[2]]||QI.rank)+'</svg><b>'+esc(x[0])+'</b><small>'+esc(QD[x[3]]||"")+'</small></a>'}).join("")+'</nav></section>':'')+
 '<p class="upd nxu"><i class="dot"></i>'+esc(D.upd||'2026年の地価公示・2025年度に売れた家（レインズ）の数字')+'</p></div>'}
else S_.main.innerHTML='<div class="wrap"><section class="hero"><h1 class="h1t">'+esc(HUB?RN+'の家と土地':(D.h1||(RN+'の家と土地の相場')))+'</h1><p class="h1p">'+esc(V2?TW.length+'の街の、実際に売れた値段と地価':HUB?TW.length+'の街の値段と地価・家を売る買う・実家と空き家':(D.sub||(TW.length+'の街・実際に売れた値段と、地価の動き')))+'</p>'+
 '<div class="fnd"><label class="fin">'+S_.IC.find+'<input id="q" type="search" placeholder="街の名前で探す（例：'+esc(D.ph||'吹田、すいた')+'）" autocomplete="off" enterkeyhint="search"></label>'+
 '<div class="sug" id="sug"></div><button class="geo" id="geo">'+S_.IC.map+'<span>いまいる場所の街を見る</span></button></div>'+DOOR+
 '<div class="tiles">'+(avM?'<button data-o="m"><small>中古マンション <span style="white-space:nowrap">平均</span></small><b><span data-n="'+Math.round(avM)+'" data-f="1">0</span><u>万円</u></b><i>→</i></button>'+
 '<button data-o="h"><small>中古一戸建て <span style="white-space:nowrap">平均</span></small><b><span data-n="'+Math.round(avH)+'" data-f="1">0</span><u>万円</u></b><i>→</i></button>':'<button data-o="pop"><small>人が増えた街</small><b><span data-n="'+TW.filter(function(t){return t.pop&&t.pop[1]>0}).length+'">0</span><u>/ '+TW.length+'</u></b><i>→</i></button>')+
 '<button data-o="up"><small>地価が上がった街</small><b><span data-n="'+nUp+'">0</span><u>/ '+TW.length+'</u></b><i>→</i></button></div>'+
 '<p class="upd"><i class="dot"></i>'+esc(D.upd||'2026年の地価公示・2025年度に売れた家（レインズ）の数字')+'</p></section>'+
 '<div id="sent"></div><div class="bar" id="bar"><div class="seg" id="seg"></div><div class="chips" id="chips"></div></div>'+
 '<div class="cnt"><h3 id="ch"></h3><small id="cs"></small></div><ol class="rk" id="rk"></ol><div id="mr"></div></div>';
S_.counts(S_.main);

/* 探す（ひらがなでも） */
var q=$("#q"),sug=$("#sug");
q.addEventListener("input",function(){/* 12/17 夜 C-23：「大阪府池田市」が見つからない → 頭の都道府県は外し、その府県の中だけで探す */var raw=q.value.trim(),pm=raw.match(/^(東京都|北海道|大阪府|京都府|.{2,3}?県)(?=.)/),pf=pm?pm[1].replace(/[都府県]$/,""):"";if(pm)raw=raw.slice(pm[0].length);else{/* 「東京 世田谷区」のように都府県のあとを空けた書き方 */var sp=raw.match(/^(\S{2,3})[\s\u3000]+(?=\S)/);if(sp&&TW.some(function(t){return t.p===sp[1]})){pf=sp[1];raw=raw.slice(sp[0].length)}}raw=raw.replace(/[\s\u3000]+/g,"");var v=kana(raw);if(!v){sug.innerHTML="";sug.classList.remove("op");return}
  var L=TW.filter(function(t){return (!pf||String(t.p||"").indexOf(pf)>=0)&&(kana(t.n).indexOf(v)>=0||kana(t.k).indexOf(v)>=0)}).sort(function(a,b){return S.p?(b.p===S.p)-(a.p===S.p):0}).slice(0,20);
  sug.innerHTML=L.length?L.map(function(t){return '<button data-id="'+t.id+'"><b>'+esc(t.n)+'</b><small>'+t.p+'</small><span>'+(S.o==="m"&&t.m?'マンション '+man(t.m[1])+'円':S.o==="h"&&t.h?'一戸建て '+man(t.h[1])+'円':'地価 '+pct(t.r8))+'</span></button>'}).join(""):'<p>見つかりません。市や区の名前で探してください</p>';sug.classList.add("op")});
[].forEach.call(document.querySelectorAll(".door [data-door]"),function(a){a.addEventListener("click",function(e){e.preventDefault();var top=$("#sent").getBoundingClientRect().top+scrollY-60;scrollTo({top:top,behavior:"smooth"})})});
if(Q.get("q")){q.value=Q.get("q");q.dispatchEvent(new Event("input"))}
sug.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;q.blur();sug.classList.remove("op");openTown(BY[b.dataset.id])});
$("#geo").addEventListener("click",function(){var b=this;if(!navigator.geolocation)return;b.classList.add("ld");$("span",b).textContent="場所を調べています…";
  navigator.geolocation.getCurrentPosition(function(p){var K=RN==="関東",x=K?(p.coords.longitude-138.4)*81+10:(p.coords.longitude-134)*82.2,y=K?(37.15-p.coords.latitude)*100+27:(36-p.coords.latitude)*100,best=null,bd=1e9;
    TW.forEach(function(t){if(!t.xy)return;var d=Math.hypot(t.xy[0]-x,t.xy[1]-y);if(d<bd){bd=d;best=t}});b.classList.remove("ld");$("span",b).textContent="いまいる場所の街を見る";
    if(best&&bd<40)openTown(best);else $("span",b).textContent=RN+"の外のようです"},function(){b.classList.remove("ld");$("span",b).textContent="場所が使えませんでした"},{timeout:8000,maximumAge:6e5})});
if($(".tiles"))$(".tiles").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;S.o=b.dataset.o;S.n=30;sync();go(true);var top=$("#sent").getBoundingClientRect().top+scrollY;scrollTo({top:top,behavior:"smooth"})});

/* 並べる */
S_.seg($("#seg"),[["",RN]].concat(PREF.map(function(p){return [p,p]})),S.p,function(v){S.p=v;S.n=30;sync();go(true)});
if(V2&&!NX){var _c=$(".cnt");_c.insertAdjacentHTML("beforeend",'<label class="osel"><span>並べ方</span><select id="osel" aria-label="並べ方">'+Object.keys(SORT).map(function(k){return '<option value="'+k+'">'+SORT[k][0]+'</option>'}).join("")+'</select></label>');
  $("#osel").addEventListener("change",function(){S.o=this.value;S.n=30;sync();go(true)})}
function sync(){if(V2&&$("#osel"))$("#osel").value=S.o;if($("#chips"))$("#chips").innerHTML=Object.keys(SORT).map(function(k){return '<button class="chip'+(S.o===k?" on":"")+'" data-o="'+k+'">'+SORT[k][0]+'</button>'}).join("");
  var u=new URLSearchParams(location.search);S.p?u.set("p",S.p):u.delete("p");S.o!=="up"?u.set("o",S.o):u.delete("o");history.replaceState(history.state,"",location.pathname+(u.toString()?"?"+u:""))}
if($("#chips"))$("#chips").addEventListener("click",function(e){var b=e.target.closest(".chip");if(!b)return;S.o=b.dataset.o;S.n=30;sync();go(true)});
function go(anim){if(NX)return nxGo(anim);var f=SORT[S.o],L=TW.filter(function(t){return (!S.p||t.p===S.p)&&f[1](t)!=null}).sort(function(a,b){return f[1](b)-f[1](a)});
  var vals=L.map(f[1]),mx=Math.max.apply(null,vals.map(Math.abs).concat([1e-9]));
  $("#ch").innerHTML=esc(S.p||RN)+(V2?"":"・"+f[0])+" <b data-n='"+L.length+"'>"+L.length+"</b>の街";$("#cs").textContent=f[3];
  $("#rk").innerHTML=L.slice(0,S.n).map(function(t,i){var v=f[1](t),w=Math.abs(v)/mx;
    return '<li><button data-id="'+t.id+'" style="--pc:'+PC[t.p]+'"><em>'+(i+1)+'</em><span class="tn"><b>'+esc(t.n)+'</b><small>'+t.p+(t.m?'・マンション '+man(t.m[1]):'')+(t.h?'・一戸建て '+man(t.h[1]):'')+'</small><i class="br'+(v<0?" neg":"")+'"><i data-w="'+w.toFixed(3)+'"></i></i></span><strong class="'+(S.o==="up"||S.o==="pop"?(v>=0?"up":"dn"):"")+'">'+f[2](t)+'</strong></button></li>'}).join("");
  $("#mr").innerHTML=L.length>S.n?'<button class="more">もっと見る（残り'+(L.length-S.n)+'の街）</button>':"";
  S_.bars($("#rk"));if(anim)S_.countUp($("#ch b"));
  if(anim&&!RM)$$("#rk li").forEach(function(li,k){if(k<12)li.animate([{opacity:0,transform:"translateY(10px)"},{opacity:1,transform:"none"}],{duration:380,delay:k*28,easing:"cubic-bezier(.2,.9,.25,1)",fill:"backwards"})});
  if(anim){var top=$("#sent").getBoundingClientRect().top+scrollY;if(scrollY>top)scrollTo({top:top,behavior:"smooth"})}}

/* ---- 新しい形：街の値段マップと一覧（?nx=1） ---- */
var MP=null,MV=null,MVT=null,HL=null;
function nightNow(){return document.documentElement.classList.contains("nt")}
function mix(a,b,t){var A=a.match(/\w\w/g).map(function(x){return parseInt(x,16)}),B=b.match(/\w\w/g).map(function(x){return parseInt(x,16)});return "rgb("+A.map(function(v,i){return Math.round(v+(B[i]-v)*t)}).join(",")+")"}
function scaleOf(o){var f=o==="h"?[0,function(t){return t.h&&t.h[1]}]:SORT[o]||SORT.up,dv=o==="up"||o==="pop",V=TW.map(function(t){return f[1](t)}).filter(function(v){return v!=null&&(!dv||v>=0)}).sort(function(a,b){return a-b});
  return function(t){var v=f[1](t);if(v==null)return null;if(dv&&v<0)return -1;var lo=0,hi=V.length;while(lo<hi){var m=(lo+hi)>>1;if(V[m]<v)lo=m+1;else hi=m}return V.length>1?lo/(V.length-1):1}}
var CL={d:["DCE7FA","1C4FC4","D98A78"],n:["46557A","FFE1A0","A06C8C"]};
function col(q){var c=CL[nightNow()?"n":"d"];if(q==null)return nightNow()?"#2A3146":"#E4E6EB";if(q<0)return "#"+c[2];return mix(c[0],c[1],Math.pow(Math.max(0,Math.min(1,q)),.85))}
function mapInit(){var svg=$("#msvg");if(!svg||!D.map)return;var xs=[],ys=[];TW.forEach(function(t){if(t.xy){xs.push(t.xy[0]);ys.push(t.xy[1])}});
  Object.keys(D.map.pref).forEach(function(k){var n=(D.map.pref[k].match(/-?\d+\.?\d*/g)||[]);for(var i=0;i+1<n.length;i+=2){xs.push(+n[i]);ys.push(+n[i+1])}});
  var X0=Math.min.apply(null,xs),X1=Math.max.apply(null,xs),Y0=Math.min.apply(null,ys),Y1=Math.max.apply(null,ys),pd=(X1-X0)*.04;
  MP={full:[X0-pd,Y0-pd,X1-X0+pd*2,Y1-Y0+pd*2]};MV=MP.full.slice();svg.setAttribute("viewBox",MV.join(" "));
  svg.innerHTML='<g class="nb">'+(D.map.nb||[]).map(function(d){return '<path d="'+d+'"/>'}).join("")+'</g><g class="pf">'+Object.keys(D.map.pref).map(function(k){return '<path data-p="'+esc(k)+'" d="'+D.map.pref[k]+'"/>'}).join("")+'</g><g class="dt"></g><g class="pl"></g><circle class="hl" r="0" cx="0" cy="0"/>';
  MP.dt=$(".dt",svg);MP.pl=$(".pl",svg);HL=$(".hl",svg);
  MP.dt.innerHTML=TW.filter(function(t){return t.xy}).map(function(t){return '<circle data-id="'+t.id+'" cx="'+t.xy[0]+'" cy="'+t.xy[1]+'"/>'}).join("");
  var C={};TW.forEach(function(t){if(!t.xy)return;var c=C[t.p]||(C[t.p]=[0,0,0]);c[0]+=t.xy[0];c[1]+=t.xy[1];c[2]++});
  MP.pl.innerHTML=PREF.filter(function(p){return C[p]}).map(function(p){var c=C[p];return '<text data-p="'+esc(p)+'" x="'+(c[0]/c[2]).toFixed(1)+'" y="'+(c[1]/c[2]).toFixed(1)+'">'+esc(p)+'</text>'}).join("");
  var tip=$("#mtip");
  function pt(e){var r=svg.getBoundingClientRect(),k=Math.max(MV[2]/r.width,MV[3]/r.height),ox=(r.width*k-MV[2])/2,oy=(r.height*k-MV[3])/2;return {x:MV[0]-ox+(e.clientX-r.left)*k,y:MV[1]-oy+(e.clientY-r.top)*k,k:k}}
  function near(e,px,any){var p=pt(e),best=null,bd=1e9;TW.forEach(function(t){if(!t.xy||(!any&&S.p&&t.p!==S.p))return;var d=Math.hypot(t.xy[0]-p.x,t.xy[1]-p.y);if(d<bd){bd=d;best=t}});return bd/p.k<=px?best:null}
  function show(t,e){if(!t){tip.hidden=true;HL.setAttribute("r",0);return}var f=SORT[S.o]||SORT.up,b=svg.parentNode.getBoundingClientRect();
    HL.setAttribute("cx",t.xy[0]);HL.setAttribute("cy",t.xy[1]);HL.setAttribute("r",(MV[2]*.026).toFixed(2));
    tip.innerHTML='<b>'+esc(t.n)+'</b><span>'+f[2](t)+'</span>';tip.hidden=false;var x=e.clientX-b.left,y=e.clientY-b.top;tip.style.left=Math.max(80,Math.min(b.width-80,x))+"px";tip.style.top=Math.max(4,y-58)+"px"}
  svg.addEventListener("pointermove",function(e){if(e.pointerType!=="mouse")return;var t=near(e,16);svg.style.cursor=t||!S.p?"pointer":"";show(t,e)});
  svg.addEventListener("pointerleave",function(){show(null)});
  svg.addEventListener("click",function(e){var t=near(e,S.p?24:14);if(t){show(t,e);setTimeout(function(){show(null)},1200);openTown(t);return}
    if(!S.p){var a=near(e,1e9,1);if(a){var b=$('#seg button[data-v="'+a.p+'"]');if(b)b.click()}}});
  var NT0=nightNow();try{new MutationObserver(function(){if(nightNow()===NT0)return;NT0=nightNow();go(false)}).observe(document.documentElement,{attributes:true,attributeFilter:["class"]})}catch(e){}}
function zoomTo(v,now){if(!MP)return;var a=MV.slice(),t0=performance.now(),d=RM||now?1:560;cancelAnimationFrame(MVT);
  (function st(n){var k=Math.min(1,Math.max(0,(n-t0)/d)),e=1-Math.pow(1-k,3);MV=a.map(function(x,i){return x+(v[i]-x)*e});$("#msvg").setAttribute("viewBox",MV.map(function(x){return x.toFixed(2)}).join(" "));size();if(k<1)MVT=requestAnimationFrame(st)})(now?t0+9:t0)}
function size(){if(!MP)return;var r=MV[2]*(S.p?.016:.0115);[].forEach.call(MP.dt.children,function(c){c.setAttribute("r",(c.classList.contains("hi")?r*1.45:r).toFixed(2))});MP.pl.setAttribute("font-size",(MV[2]*.048).toFixed(2));
  $("#msvg").style.setProperty("--sw",(MV[2]*.0035).toFixed(3)+"px")}
function mapPaint(){if(!MP)return;var f=SORT[S.o]||SORT.up,sc=scaleOf(S.o),top={};
  TW.filter(function(t){return (!S.p||t.p===S.p)&&f[1](t)!=null}).sort(function(a,b){return f[1](b)-f[1](a)}).slice(0,5).forEach(function(t){top[t.id]=1});
  [].forEach.call(MP.dt.children,function(c){var t=BY[c.dataset.id],q=sc(t),off=S.p&&t.p!==S.p;c.setAttribute("fill",col(q));c.classList.toggle("off",!!off);c.classList.toggle("hi",!!top[t.id]&&!off);c.classList.toggle("na",q==null)});
  $$(".pf path",$("#msvg")).forEach(function(p){p.classList.toggle("on",!S.p||p.dataset.p===S.p)});
  [].forEach.call(MP.pl.children,function(x){x.classList.toggle("off",!!S.p)});
  var dv=S.o==="up"||S.o==="pop",c=CL[nightNow()?"n":"d"];
  $("#mlg").innerHTML=(dv?'<span class="ng"><i style="background:#'+c[2]+'"></i>下がった</span>':'')+'<span class="gl"><small>'+(dv?"少し上がった":"安い")+'</small><i style="background:linear-gradient(90deg,#'+c[0]+',#'+c[1]+')"></i><small>'+(dv?"大きく上がった":"高い")+'</small></span><span class="hi5"><i></i>上位5つ</span>';
  size()}
function nxGo(anim){var f=SORT[S.o]||SORT.up,L=TW.filter(function(t){return (!S.p||t.p===S.p)&&f[1](t)!=null}).sort(function(a,b){return f[1](b)-f[1](a)}),sc=scaleOf(S.o);
  $("#ch").innerHTML=esc(S.p||RN)+" <b data-n='"+L.length+"'>"+L.length+"</b>の街";var nn=TW.filter(function(t){return !S.p||t.p===S.p}).length-L.length;$("#cs").textContent=f[0]+(nn>0?"・この数字がない街 "+nn+"は出していません":"");
  $$("#mt button").forEach(function(b){b.classList.toggle("on",b.dataset.o===S.o);b.setAttribute("aria-selected",b.dataset.o===S.o)});
  $("#rk").innerHTML=L.slice(0,S.n).map(function(t,i){var v=f[1](t),sub=S.o==="up"?(t.m?"マンション "+man(t.m[1])+"円":t.pop?"人口 "+cm(t.pop[0])+"人":""):("地価 "+pct(t.r8));
    return '<li><button data-id="'+t.id+'"><em>'+(i+1)+'</em><i class="nxd" style="background:'+col(sc(t))+'"></i><span class="tn"><b>'+esc(t.n)+'</b><small>'+esc(t.p)+(sub?'・'+sub:'')+'</small></span><strong class="'+(S.o==="up"||S.o==="pop"?(v>=0?"up":"dn"):"")+'">'+f[2](t)+'</strong></button></li>'}).join("");
  $("#mr").innerHTML=L.length>S.n?'<button class="more">もっと見る（残り'+(L.length-S.n)+'の街）</button>':"";
  if(anim)S_.countUp($("#ch b"));
  if(anim&&!RM)$$("#rk li").forEach(function(li,k){if(k<10)li.animate([{opacity:0,transform:"translateY(6px)"},{opacity:1,transform:"none"}],{duration:320,delay:k*22,easing:"cubic-bezier(.2,.9,.25,1)",fill:"backwards"})});
  pbPaint(f)}
/* 12/4 競合くらべ（家と土地は写真0で負け）：府県ごとの顔の写真（Wikimedia Commons・撮影者とライセンスは下に必ず出す） */
var PPH={"大阪":["e41c4c1b","中之島","Guilhem Vellut・CC BY 2.0"],"京都":["9873561d","東寺","Raita Futo・CC BY 2.0"],"兵庫":["d2913a56","神戸港","663highland・CC BY 2.5"],"奈良":["b48bdd2e","平城宮跡","663highland・CC BY-SA 4.0"],"滋賀":["bb99bc31","彦根城","Jnn・CC BY 2.1 jp"],"和歌山":["3db431ab","和歌山城","663highland・CC BY 2.5"],
 "東京":["52d422d3","丸の内","Basile Morin・CC BY-SA 4.0"],"神奈川":["1b7f2fc3","みなとみらい","Matthide127・CC0"],"埼玉":["87c183f0","川越氷川神社","Ocdp・CC BY-SA 3.0"],"千葉":["f59a621b","千葉ポートタワー","くろふね・CC BY-SA 4.0"],"茨城":["2eefabb3","偕楽園","Σ64・CC BY 4.0"],"栃木":["764a028e","日光東照宮","lumoplank・CC0"],"群馬":["016d6e50","草津温泉","くろふね・CC BY-SA 4.0"]};
/* 12/4 owner「不動産の新しいマップなに？見にくい」→ 点の地図をやめ、府県ごとの真ん中の値を横棒で並べる（押すとその府県の街だけ） */
function pbPaint(f){var dv=S.o==="up"||S.o==="pop",R=PREF.map(function(p){var V=TW.filter(function(t){return t.p===p&&f[1](t)!=null}).sort(function(a,b){return f[1](a)-f[1](b)});if(!V.length)return null;
    var md=V[(V.length-1)>>1],up=dv?V.filter(function(t){return f[1](t)>0}).length:0;return {p:p,t:md,v:f[1](md),n:V.length,up:up}}).filter(Boolean).sort(function(a,b){return b.v-a.v}),
    mx=Math.max.apply(null,R.map(function(r){return Math.abs(r.v)}))||1;
  $("#pb").innerHTML='<p class="pbh">'+esc(dv?(S.o==="up"?"街の地価の上がり幅（真ん中の街）":"5年の人の増減（真ん中の街）"):f[0].replace(/順$/,"")+"（真ん中の街）")+'</p>'+R.map(function(r){
    return '<button type="button" class="pbr'+(PPH[r.p]?" pbp":"")+(S.p===r.p?" on":"")+'" data-p="'+esc(r.p)+'" aria-pressed="'+(S.p===r.p)+'">'+(PPH[r.p]?'<span class="pbi"><img alt="" loading="lazy" decoding="async" src="/assets/ph/m/'+PPH[r.p][0]+'.webp" onerror="this.onerror=null;this.src=this.src.replace(\'/ph/m/\',\'/ph/\')"></span>':'')+'<span class="pbn">'+esc(r.p)+'</span><span class="pbb"><i class="'+(r.v<0?"dn":"")+'" style="width:'+Math.max(3,Math.abs(r.v)/mx*100).toFixed(1)+'%"></i></span><b class="'+(dv?(r.v>=0?"up":"dn"):"")+'">'+f[2](r.t)+'</b><small>'+r.n+'の街'+(dv&&S.o==="up"?'・上がった '+r.up:'')+'</small></button>'}).join("")+
    '<p class="pbc">写真：'+R.filter(function(r){return PPH[r.p]}).map(function(r){return esc(PPH[r.p][1]+'（'+PPH[r.p][2]+'）')}).join('、')+'・Wikimedia Commons</p>'}
if(NX){$("#pb").addEventListener("click",function(e){var b=e.target.closest(".pbr");if(!b)return;var p=S.p===b.dataset.p?"":b.dataset.p,sb=$('#seg button[data-v="'+p+'"]');if(sb)sb.click()});$("#mt").addEventListener("click",function(e){var b=e.target.closest("button[data-o]");if(!b)return;S.o=b.dataset.o;S.n=10;sync();go(true)});S.n=10;if(!SORT[S.o])S.o="up"}
$("#mr").addEventListener("click",function(e){if(e.target.closest(".more")){S.n+=NX?20:30;go(false)}});
$("#rk").addEventListener("click",function(e){var b=e.target.closest("button[data-id]");if(b)openTown(BY[b.dataset.id])});
sync();go(false);
/* 12/9 印が画面の下にある時（開いた直後など）も「貼り付き」になり、上に戻すと一覧が跳ねていた → 印が上へ抜けた時だけ */new IntersectionObserver(function(e){$("#bar").classList.toggle("stuck",!e[0].isIntersecting&&e[0].boundingClientRect.top<0)}).observe($("#sent"));

/* 1つの街（4つの数をセットで：平均・件数・広さ・築年） */
function cmp(v,a,lab){if(v==null||!a)return "";var mx=Math.max(v,a),d=Math.round(v-a);
  return '<div class="cmp"><div><span>この街</span><i><i data-w="'+(v/mx).toFixed(3)+'" style="background:var(--pc)"></i></i><b>'+man(v)+'</b></div><div><span>'+lab+'</span><i><i data-w="'+(a/mx).toFixed(3)+'"></i></i><b>'+man(a)+'</b></div>'+
   '<p>'+lab+'より'+(d===0?"同じくらい":man(Math.abs(d))+"円"+(d>0?"高い":"安い"))+'</p></div>'}
function openTown(t){if(!t)return;try{dispatchEvent(new CustomEvent("tn-town",{detail:{n:t.n,id:t.id||""}}))}catch(e){}var pa=PA[t.p]||{},trend=t.r7==null||t.r8==null?"":t.r8>t.r7?"前の年より上がり幅が大きくなりました。":t.r8<t.r7?"前の年より上がり幅が小さくなりました。":"前の年と同じくらいです。";
  var nm=esc(t.n),moushi="/moushikomi?lite=1&machi="+t.id+"&want="+encodeURIComponent("査定してほしい");
  S_.sheet('<div class="bd tw" style="--pc:'+PC[t.p]+'"><div class="lb"><span class="g" style="color:'+PC[t.p]+'">'+PF[t.p]+'</span>'+(t.rk?'<span>地価の上がり幅 '+t.rk+'位／'+t.of+'</span>':"")+'</div>'+
   '<h2>'+esc(t.n)+'</h2><div class="hero2"><div><small>住宅地の地価 1年の動き</small><b class="'+(t.r8>=0?"up":"dn")+'"><span data-n="'+(t.r8||0)+'" data-d="1" data-pre="'+(t.r8>0?"+":"")+'">0</span>%</b></div><p>'+(t.r7!=null?"前の年は"+pct(t.r7)+"。":"")+trend+'</p></div>'+
   (t.m?'<section class="pc"><h3>中古マンション<small>2025年度に売れた '+t.m[0]+'件の平均</small></h3><div class="big"><span data-n="'+Math.round(t.m[1])+'" data-f="1">0</span><u>万円</u></div><ul class="four"><li><small>件数</small>'+t.m[0]+'件</li><li><small>広さ</small>'+Math.round(t.m[2])+'㎡</li><li><small>築年数</small>'+Math.round(t.m[3])+'年</li><li><small>1㎡あたり</small>'+t.m[4].toFixed(1)+'万円</li></ul>'+cmp(t.m[1],pa.m,PF[t.p]+"の平均")+'</section>':"")+
   (t.h?'<section class="pc"><h3>中古の一戸建て<small>2025年度に売れた '+t.h[0]+'件の平均</small></h3><div class="big"><span data-n="'+Math.round(t.h[1])+'" data-f="1">0</span><u>万円</u></div><ul class="four"><li><small>件数</small>'+t.h[0]+'件</li><li><small>土地</small>'+Math.round(t.h[2])+'㎡</li><li><small>建物</small>'+Math.round(t.h[3])+'㎡</li><li><small>築年数</small>'+Math.round(t.h[4])+'年</li></ul>'+cmp(t.h[1],pa.h,PF[t.p]+"の平均")+'</section>':"")+
   (t.t?'<section class="pc"><h3>土地<small>2025年度に売れた '+t.t[0]+'件の平均</small></h3><div class="big"><span data-n="'+t.t[1]+'" data-d="1">0</span><u>万円／㎡</u></div><ul class="four"><li><small>件数</small>'+t.t[0]+'件</li><li><small>平均の広さ</small>'+Math.round(t.t[3])+'㎡</li><li><small>平均の値段</small>'+man(t.t[2])+'円</li><li><small>府県の平均</small>'+(pa.t?pa.t.toFixed(1)+'万円／㎡':"—")+'</li></ul></section>':"")+
   ((t.pop||t.ak)?'<section class="pc"><h3>くらしの数字<small>国勢調査・住宅土地統計調査</small></h3><ul class="three">'+
     (t.pop?'<li><small>人口（2025年）</small><b>'+t.pop[0].toLocaleString()+'人</b><span class="'+(t.pop[1]>=0?"up":"dn")+'">5年で'+pct(t.pop[1])+'</span></li>':"")+
     (t.o!=null?'<li><small>65歳以上</small><b>'+t.o+'%</b></li>':"")+(t.ak!=null?'<li><small>空き家の割合</small><b>'+t.ak+'%</b><span>'+PF[t.p]+' '+(pa.ak||"—")+'%</span></li>':"")+'</ul></section>':"")+
   '<div class="acts"><a class="pr" href="'+moushi+'">'+nm+'の家、いくらで売れるか無料で聞く</a>'+
   (t.buy?'<div class="buy"><small>'+nm+'でいま売り出し中（広告・Yahoo!不動産）</small><div>'+["マンション","一戸建て","土地"].map(function(l,i){return t.buy[i]?'<a href="'+esc(t.buy[i])+'" target="_blank" rel="nofollow noopener sponsored">'+l+'</a>':""}).join("")+'</div></div>':"")+
   '<a href="/machi/'+t.id+'">'+nm+'のくわしいページ</a>'+(t.kt?'<a href="'+t.kt+'">解体の補助金</a>':'<a href="/ikura?machi='+t.id+'">売れた値段から目安</a>')+'</div>'+
   '<p class="cr">どれも街の平均で、1軒ずつの値段ではありません。広さ・築年数・駅からの近さで大きく変わります。</p></div>')}

S_.onNav(function(a){if(a==="geo"){scrollTo({top:0,behavior:"smooth"});$("#geo").click();return}if(a==="find"){scrollTo({top:0,behavior:"smooth"});setTimeout(function(){q.focus()},350);S_.navCur("find")}
  else{S_.navCur("rank");var top=$("#sent").getBoundingClientRect().top+scrollY;scrollTo({top:top,behavior:"smooth"})}});
S_.ready();
/* 11/20 関東の街の位置は関東の地図の形（scripts/shin_kanto.py proj）で比べる。前は関西の形で比べて「関東の外のようです」になっていた。
   下のバーの「近くの街」（ほかのページから ?geo=1 で来た時も） */
if(Q.get("geo")==="1")setTimeout(function(){var g=$("#geo");if(g)g.click()},400);
})();
