/* 新しいHP：おかいもの。役目＝楽天・Yahoo!・Amazon を1つの画面で見比べる。こだわり＝いちばん安いお店が光る。
   値段は燈が毎日作る okai-shin.json。ページに入れた物をすぐ出し、新しい物が取れたら差し替える。 */
(function(){
"use strict";
var S_=window.SHIN,$=S_.$,$$=S_.$$,esc=S_.esc,RM=S_.RM,D=S_.data;
/* 12/4 owner「お買い物もお洒落に・もっと使いやすく」→ 新しい形（?nx=1）：品物の写真の棚。いちばん安い品物の写真・同じ量あたりの値段・どこが安いか、を1枚に。 */
var NX=(function(pg){var on=false;try{var m=location.search.match(/[?&]nx=([01])/);if(m)localStorage.setItem("tn_nx",m[1]);on=localStorage.getItem("tn_nx")!=="0"}catch(e){on=!/[?&]nx=0/.test(location.search)}
  if(on){var H=document.documentElement;H.classList.add("nx","nx-"+pg);if(!document.getElementById("nxcss")){var l=document.createElement("link");l.id="nxcss";l.rel="stylesheet";l.href="/shin/nx.css?v=15";document.head.appendChild(l)}}return on})("kau");
var SC={"楽天":"#BF0000","Yahoo!":"#6B3FD4","Amazon":"#E38800"};
var MYK="kau_my",MY=[];try{MY=JSON.parse(localStorage.getItem(MYK)||"[]")}catch(e){MY=[]}
function saveMy(){try{localStorage.setItem(MYK,JSON.stringify(MY))}catch(e){}}
function yen(v){return Math.round(v).toLocaleString()+"円"}/* 12/14 夜 UIUX：紙コップ 2.45円と2.64円がどちらも「3円」で「Yahoo!が安い」と見えた→100円未満の1個あたりは小数1けた */function yu(v){return v<100?(Math.round(v*10)/10).toLocaleString(undefined,{minimumFractionDigits:v<10?1:0,maximumFractionDigits:1})+"円":yen(v)}
/* 12/23：大きい字の値段だけ整数に丸めていて、おしりふき1.5円が「2円」・ゴミ袋7.5円が「8円」になっていた → 100円未満は小数1けた（yu と同じ） */function dn(v){return v<100&&Math.round(v*10)%10?'data-n="'+(Math.round(v*10)/10)+'" data-d="1"':'data-n="'+Math.round(v)+'"'}
function per(c,o){if(c.unit!=="1L・1kg")return c.unit+"あたり";return o.ut||(/\d\s*(kg|g)(?![a-z])/i.test(o.a||"")?"1kgあたり":"1Lあたり")}
function icon(k){return '<svg viewBox="0 0 24 24">'+(D.ic[k]||"")+'</svg>'}
function amzUrl(c){return "https://www.amazon.co.jp/s?k="+encodeURIComponent(c.nm+(c.unit==="1L・1kg"?" 詰め替え":""))+"&tag="+D.amz}
function drop(o){var h=o.h;if(!h||h.length<5)return 0;var mx=Math.max.apply(null,h),mn=Math.min.apply(null,h);return o.p<=mn&&mx>=o.p*1.03?Math.round((1-o.p/mx)*100):0}
function bfOf(k){return (D.bf||[]).filter(function(b){return b.k===k})}
/* お店ごとのいちばん安い物 */
function shops(c){var b={};c.o.forEach(function(o){if(!b[o.w]||o.u<b[o.w].u)b[o.w]=o});return b}
/* 12/13 夜（Astra）実操作：①クエン酸の中にドライフルーツが混ざる ②1kgあたりと1Lあたりが同じ順位に並ぶ → 半分以上の品が種類の名前を含む時は含まない品を外す・量の単位はいちばん安い品と同じ物だけで比べる */
function clean(c){try{var nm=String(c.nm||"").replace(/[\s・（）()]/g,"");if(nm.length>=2){var hit=c.o.filter(function(o){return String(o.n||"").replace(/\s/g,"").indexOf(nm)>=0});if(hit.length>=Math.ceil(c.o.length/2)&&hit.length<c.o.length)c.o=hit}
 if(c.unit==="1L・1kg"&&c.o.length){var u0=per(c,c.o[0]);c.o=c.o.filter(function(o){return per(c,o)===u0})}}catch(e){}}
function stat(){var win={"楽天":0,"Yahoo!":0},dr=0;D.cats.forEach(function(c){clean(c);c.best=c.o[0];c.sh=shops(c);if(c.sh["楽天"]&&c.sh["Yahoo!"]){var tie=yu(c.sh["楽天"].u)===yu(c.sh["Yahoo!"].u);/* 12/17 夜 C-4：同じ値段も先の店の勝ちに数えていた → 同じ値段は別に数える */if(tie)win.t=(win.t||0)+1;else win[c.best.w]=(win[c.best.w]||0)+1;win.n=(win.n||0)+1}/* 12/14 2店そろった物だけ勝ち負けに数える */c.dr=0;c.o.forEach(function(o){var d=drop(o);if(d){dr++;c.dr=Math.max(c.dr,d)}})});return {win:win,dr:dr}}
var ST=stat(),BY={};D.cats.forEach(function(c){BY[c.k]=c});
function when(at){var m=/(\d{4})-(\d\d)-(\d\d) (\d\d:\d\d)/.exec(at||"");return m?(+m[2])+"月"+(+m[3])+"日 "+m[4]:""}
function kana(s){s=String(s||"");try{s=s.normalize("NFKC")}catch(e){}return s.toLowerCase().replace(/[ァ-ン]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96)}).replace(/\s/g,"")}
var SYN={"といれ":"tp","といぺ":"tp","てぃっしゅ":"tissue","はなかみ":"tissue","おむつ":"diaper","おしり":"wipes","みず":"water","すい":"water","たんさん":"soda","こめ":"rice","おこめ":"rice","ちゃ":"tea","おちゃ":"tea","こーひー":"coffee","まめ":"beans","せんざい":"detergent","せんたく":"detergent","じゅうなん":"softener","しゃんぷー":"shampoo","ぼでぃ":"bodysoap","しょっき":"dish","だいどころ":"dish","ごみ":"trash","ぶくろ":"trash","でんち":"battery","ますく":"mask","ぱすた":"pasta","すぱげ":"pasta","いぬ":"dogfood","どっぐ":"dogfood","ねこ":"catfood","きゃっと":"catfood","むぎちゃ":"mugicha","ぽかり":"sports","すぽーつ":"sports","こーら":"cola","さいだー":"cola","やさい":"vjuice","とうにゅう":"soymilk","うどん":"noodle","そば":"noodle","そうめん":"noodle","おーと":"oatmeal","なっつ":"nuts","いんすたんと":"instcoffee","さとう":"sugar","こむぎ":"flour","はくりき":"flour","しょうゆ":"soy","あぶら":"oil","ひょうはく":"bleach","はいたー":"bleach","といれせんざい":"toiletclean","あるこーる":"alcohol","こんでぃしょなー":"conditioner","りんす":"conditioner","はんどそーぷ":"handsoap","まうすうぉっしゅ":"mouthwash","うがい":"mouthwash","はみがき":"toothpaste","はぶらし":"toothbrush","めんぼう":"menbou","なぷきん":"napkin","かいご":"adultdiaper","うぇっと":"wettissue","じっぷろっく":"freezer","ほぞん":"freezer","てぶくろ":"gloves","かいろ":"kairo","たん4":"battery4","ねこずな":"catlitter","ぺっとしーつ":"petsheet","こなみるく":"powdermilk","ぷろていん":"protein","てあらい":"handsoap","じょきん":"alcohol","みるく":"powdermilk","さらだあぶら":"oil","しーつ":"petsheet","ぶどうとう":"sugar","ごまあぶら":"sesameoil","おりーぶ":"olive","おす":"vinegar","みりん":"mirin","りょうりしゅ":"ryorishu","まよ":"mayo","みそ":"miso","かれー":"curry","しょくせんき":"dishwasher","きっちんはいたー":"kbleach","らっぷ":"wrap","あるみ":"foil","くっきんぐ":"cooksheet","かみこっぷ":"papercup","かみざら":"paperplate","こなせんざい":"powderdet","じぇるぼーる":"gelball","おふろ":"bathclean","ふぁぶりーず":"fabreeze","しょうしゅう":"fabreeze","じゅうそう":"jusou","くえんさん":"citric","くいっくる":"floorsheet","ゆか":"floorsheet","こぴーようし":"copypaper","かみ":"copypaper","ふろす":"floss","いとようじ":"floss","しかん":"interdental","こっとん":"cottonpad","こんたくと":"contactsol","ぎゅうにゅう":"longmilk","あまざけ":"amazake","ぽてち":"chips","ぽてと":"chips","かっぷめん":"cupnoodle","かっぷらーめん":"cupnoodle","いぬのおやつ":"dogtreat","ちゅーる":"churu"};

if(NX)S_.main.innerHTML='<div class="wrap nxw"><section class="hero"><h1 class="h1t">日用品の値段くらべ</h1><p class="h1p">楽天とYahoo!ショッピングの送料込みの値段を、毎日くらべています</p>'+
 '<div class="fnd"><label class="fin">'+S_.IC.find+'<input id="q" type="search" placeholder="品物で探す（例：ティッシュ、おむつ）" autocomplete="off" enterkeyhint="search"></label><div class="sug" id="sug"></div></div>'+
 '<p class="upd"><i class="dot"></i><span id="at"></span></p></section>'+
 '<div id="bfx"></div><div id="dpx"></div><div id="myx"></div>'+
 '<div id="sent"></div><section class="nxp nxkau"><div class="nxh"><h2>いちばん安い値段</h2><small>送料込み・同じ量あたり</small></div><div class="bar nxbar" id="bar"><div class="seg" id="seg"></div></div>'+
 '<div class="cnt"><h3 id="ch"></h3></div><div class="kg nxg" id="kg"></div></section>'+
 '<nav class="nxp nxgo"><div class="nxh"><h2>おかいもの、ほかに</h2></div><div class="nxt"><a href="/nesage"><svg viewBox="0 0 24 24"><path d="M4 7l6 6 4-4 6 6"/><path d="M20 10v5h-5"/></svg><b>本当に安い？</b><small>セールの値段を、ふだんの値段とくらべる</small></a><a href="/otoku"><svg viewBox="0 0 24 24"><path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/></svg><b>お得な物</b><small>セール・値下がり・宿の入口</small></a><a href="/furusato"><svg viewBox="0 0 24 24"><rect x="3.5" y="8" width="17" height="12.5" rx="2"/><path d="M3.5 12h17M12 8v12.5M12 8c-1.5-3.5-6-4-6-1.5S9.5 8 12 8c2.5 0 6 1 6-1.5S13.5 4.5 12 8"/></svg><b>ふるさと納税</b><small>寄付1万円あたりの量でくらべる</small></a><a href="/present"><svg viewBox="0 0 24 24"><rect x="3.5" y="9" width="17" height="11.5" rx="2"/><path d="M3.5 13h17M12 9v11.5M12 9c-1.5-3.5-6-4-6-1.5S9.5 9 12 9c2.5 0 6 1 6-1.5S13.5 5.5 12 9"/></svg><b>クリスマスプレゼント</b><small>年齢と相手で選ぶ・レビューの多い物</small></a><a href="/hatsuuri"><svg viewBox="0 0 24 24"><path d="M5 8h14l-1 12.5H6z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg><b>初売り・福袋</b><small>お店ごとの初売りの日と時間</small></a></div></nav></div>';
else S_.main.innerHTML='<div class="wrap"><section class="hero"><h1 class="h1t">日用品の値段くらべ</h1><p class="h1p">楽天とYahoo!ショッピングの値段を1つの画面で（Amazonは押すと検索で開きます）</p>'+(document.documentElement.classList.contains("lk-kn")?'<p class="kno kno2"><span>ほかに</span><a href="/nesage">値下がりした物</a><a href="/furusato">ふるさと納税</a></p>':'')+
 '<div class="fnd"><label class="fin">'+S_.IC.find+'<input id="q" type="search" placeholder="品物で探す（例：ティッシュ、おむつ）" autocomplete="off" enterkeyhint="search"></label><div class="sug" id="sug"></div></div>'+
 '<div class="tiles" id="tl"></div><p class="upd"><i class="dot"></i><span id="at"></span></p></section>'+
 '<div id="bfx"></div><div id="myx"></div>'+
 '<div id="sent"></div><div class="bar" id="bar"><div class="seg" id="seg"></div></div>'+
 '<div class="cnt"><h3 id="ch"></h3><small>いちばん安い値段（送料込み）</small></div><div class="kg" id="kg"></div>'+
 '<p class="cr kcr">1L・1枚など同じ量あたりの値段で比べています。値段は調べた時のもので、お店で変わることがあります。お店へのリンクは広告（PR）です。</p></div>';

function head(){if(NX){$("#at").textContent=when(D.at)+" に調べた値段・"+D.cats.reduce(function(s,c){return s+c.o.length},0)+"件から";dpBox();return}$("#tl").innerHTML=
  '<button data-a="w"><small>楽天の方が安い（楽天とYahoo!で比べて）</small><b><span data-n="'+(ST.win["楽天"]||0)+'">0</span><u>/ '+(ST.win.n||0)+'種類</u></b></button>'+
  '<button data-a="w"><small>Yahoo!の方が安い（楽天とYahoo!で比べて）</small><b><span data-n="'+(ST.win["Yahoo!"]||0)+'">0</span><u>/ '+(ST.win.n||0)+'種類'+(ST.win.t?'・同じ値段 '+ST.win.t:'')+'</u></b></button>'+
  '<button data-a="drop"><small>値下がり中</small><b><span data-n="'+ST.dr+'">0</span><u>件</u></b><i>→</i></button>';
  $("#at").textContent=when(D.at)+" に調べた値段・"+D.cats.reduce(function(s,c){return s+c.o.length},0)+"件から";S_.counts($("#tl"))}
head();
if($("#tl"))$("#tl").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;if(b.dataset.a==="drop")openDrop();else{var top=$("#sent").getBoundingClientRect().top+scrollY;scrollTo({top:top,behavior:"smooth"})}});

/* 探す */
var q=$("#q"),sug=$("#sug");
function hit(v){v=kana(v);if(!v)return [];var out=[];D.cats.forEach(function(c){if(kana(c.nm).indexOf(v)>=0)out.push(c)});
  /* 12/21 帳面 C-4：「45L」のような規格で探すと品物の名前に当たらず出なかった → 商品名にも当てる（名前で当たった種類の後ろ） */D.cats.forEach(function(c){if(out.indexOf(c)<0&&(c.o||[]).some(function(o){return kana(o.n).indexOf(v)>=0}))out.push(c)});
  Object.keys(SYN).forEach(function(s){if((s.indexOf(v)===0||v.indexOf(s)===0)&&BY[SYN[s]]&&out.indexOf(BY[SYN[s]])<0)out.push(BY[SYN[s]])});return out.slice(0,6)}
q.addEventListener("input",function(){var v=q.value.trim();if(!v){sug.classList.remove("op");return}var L=hit(v);
  sug.innerHTML=L.length?'<p>全'+D.cats.length+'種類から探しています</p>'+L.map(function(c){return '<button data-k="'+c.k+'"><b>'+esc(c.nm)+'</b><small>'+per(c,c.best)+'</small><span>'+yu(c.best.u)+'〜</span></button>'}).join(""):'<p>まだ調べていない品物です。下の一覧から選んでください</p>';sug.classList.add("op")});
sug.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;q.blur();sug.classList.remove("op");openKind(BY[b.dataset.k])});

/* ブラックフライデー（夜が確かめた行だけ・11/25 1:59 まで） */
function bfBox(){var L=D.bf||[],end=D.bfEnd&&new Date(D.bfEnd.replace(" ","T")+":00+09:00");if(!L.length||(end&&Date.now()>end)){$("#bfx").innerHTML="";return}
  $("#bfx").innerHTML='<section class="bfx"><div class="cnt"><h3>ブラックフライデーで安い物</h3><small>11/25（水）1:59まで</small></div><div class="bfs">'+L.slice(0,12).map(function(b){
    return '<a href="'+esc(b.url)+'" target="_blank" rel="nofollow noopener sponsored" style="--sc:'+(SC[b.w]||"#888")+'"><span class="sp">'+esc(b.w)+'</span><b>'+esc(b.n)+'</b><small>'+esc(b.q||"")+'</small><strong>'+esc(b.p)+'</strong>'+(b.cp?'<em>'+esc(b.cp)+'</em>':"")+'<i>'+when(b.at).replace(/^\d+月\d+日 /,"")+' に確かめた</i></a>'}).join("")+'</div></section>'}
bfBox();

/* いつもの物（この端末だけに覚える） */
function myBox(){var L=MY.map(function(k){return BY[k]}).filter(Boolean);
  $("#myx").innerHTML=L.length?(NX?'<section class="nxp myx"><div class="nxh"><h2>いつもの物</h2><small>この端末に保存</small></div><div class="kg nxg">':'<section class="myx"><div class="cnt"><h3>いつもの物</h3><small>この端末に保存</small></div><div class="kg">')+L.map(card).join("")+'</div></section>':"";
  if(L.length)S_.counts($("#myx"))}
myBox();

/* 種類のカード：いちばん安い値段と、お店ごとの棒 */
function pimg(o,c){return o&&o.img?'<img src="'+esc(o.img)+'" alt="" loading="lazy" decoding="async" onload="this.classList.add(\x27ld\x27);this.parentNode.classList.add(\x27hasim\x27)" onerror="this.remove()">':""}
function nxCard(c){var b=c.best,sh=c.sh,ot=["楽天","Yahoo!"].filter(function(w){return w!==b.w&&sh[w]})[0],d=drop(b);
  return '<button class="kc nxk" data-k="'+c.k+'"><span class="nxph"><span class="nxic">'+icon(c.k)+'</span>'+pimg(b,c)+(d?'<span class="nxdr">値下がり</span>':"")+'</span>'+
   '<span class="nxkb"><b class="knm'+(c.nm.length>=8?' nxkL':'')+'">'+esc(c.nm)+'</b><small>'+per(c,b)+'</small><strong><span '+dn(b.u)+' data-f="1">0</span><u>円</u></strong><small class="nxtt">'+esc(b.a)+'で'+Math.round(b.p).toLocaleString("ja-JP")+'円</small>'+
   /* 12/14 夜の UI/UX 調べ：くらべる2店目が無いのに「楽天が安い」と言っていた → 1店だけの時は勝ちを出さない *//* 12/17 PC の目視：乾電池が両方31円なのに「楽天が安い」→ 同じ値段の時は「同じ値段」 */(ot&&yu(sh[ot].u)===yu(b.u)?'<span class="nxwn"><i style="background:#8a8f98"></i>楽天とYahoo!で同じ値段</span>':'<span class="nxwn"><i style="background:'+SC[b.w]+'"></i>'+b.w+(ot?'が安い':'の値段だけ')+'</span>')+(ot?'<span class="nxot">'+ot+'は'+yu(sh[ot].u)+'</span>':'<span class="nxot">'+["楽天","Yahoo!"].filter(function(w){return w!==b.w})[0]+'には同じ物なし</span>')+'</span></button>'}
function dpBox(){var x=$("#dpx");if(!x)return;var L=[];D.cats.forEach(function(c){var m=null,md=0;c.o.forEach(function(o){var d=drop(o);if(d>md){md=d;m=o}});if(m)L.push([c,m,md])});L.sort(function(a,b){return b[2]-a[2]});
  x.innerHTML=L.length?'<section class="nxp nxdp'+(L.length<4?' nxdpS':'')+'"><div class="nxh"><h2>いま値下がり中</h2><small>30日で最安・'+L.length+'種類</small></div><div class="nxdps">'+L.slice(0,8).map(function(z){var c=z[0],o=z[1];
    return '<button class="kc nxdc" data-k="'+c.k+'" data-o="'+c.o.indexOf(o)+'"><span class="nxph"><span class="nxic">'+icon(c.k)+'</span>'+pimg(o,c)+'<span class="nxdr">−'+z[2]+'%</span></span><b>'+esc(c.nm)+'</b><small>'+per(c,o)+' <strong>'+yu(o.u)+'</strong></small></button>'}).join("")+'</div></section>':""}
function card(c){if(NX)return nxCard(c);var b=c.best,sh=c.sh,mx=0;Object.keys(sh).forEach(function(w){mx=Math.max(mx,sh[w].u)});
  return '<button class="kc" data-k="'+c.k+'"><span class="ki">'+icon(c.k)+'</span>'+(/* 12/22 値段を出している店の品が下がった時だけ（お米は楽天の品が下がったのに Yahoo! の340円に付いていた） */drop(b)?'<span class="dr">値下がり</span>':"")+'<b class="knm">'+esc(c.nm)+'</b>'+
   '<span class="kp"><small>'+per(c,b)+'</small><strong><span '+dn(b.u)+' data-f="1">0</span>円</strong></span>'+
   '<span class="ks">'+["楽天","Yahoo!"].map(function(w){var o=sh[w];return o?'<span class="'+(w===b.w?"win":"")+'"><em>'+w+'</em><i><i data-w="'+(o.u/mx).toFixed(3)+'"></i></i><b>'+yu(o.u)+'</b></span>':'<span class="no"><em>'+w+'</em><i></i><b>なし</b></span>'}).join("")+'</span></button>'}
var cur="";
/* 12/4 種類を足したら、ページを作り直す前でも新しい分け方・絵で出す（okai-shin.json の groups・ic） */
function segs(){var G=[["","すべて"]].concat(D.groups.map(function(g){return [g[0],g[0]]}));if(cur&&!D.groups.some(function(g){return g[0]===cur}))cur="";var o=$("#seg"),nb=o.cloneNode(false);o.parentNode.replaceChild(nb,o);S_.seg(nb,G,cur,function(v){cur=v;grid(true)})}
segs();
var AB3=0,ALL3=0;try{var _a3=localStorage.getItem("tn_ab3");if(_a3===null){_a3=Math.random()<.5?"1":"0";localStorage.setItem("tn_ab3",_a3)}AB3=_a3==="1"?1:0;var _q3=/[?&]km=([01])/.exec(location.search);if(_q3)AB3=+_q3[1]}catch(e){}
function ab3c(t){if(navigator.webdriver)return;try{window.SHIN_COUNT&&window.SHIN_COUNT("クリック：買い物比べ"+(AB3?"B":"A")+"｜"+t)}catch(e){}}
setTimeout(function(){ab3c("表示")},1500);document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("#kg a[href],#kg .kc");if(a)ab3c("品物")},true);
function grid(anim){var ks=cur?D.groups.filter(function(g){return g[0]===cur})[0][1]:D.cats.map(function(c){return c.k});
  var L=ks.map(function(k){return BY[k]}).filter(Boolean);$("#ch").innerHTML=esc(cur||"すべて")+" <b>"+L.length+"</b>種類";
  /* 12/11 スマホで高さ14,000px（82種類ぜんぶ）＝長すぎ → 半分の人だけ「すべて」は16種類＋もっと見る（買い物比べA/B・7日で判定） */
  var cutN=AB3&&!cur&&!ALL3&&L.length>20?16:0;
  $("#kg").innerHTML=(cutN?L.slice(0,cutN):L).map(card).join("")+(cutN?'<button type="button" class="more" id="kmore" style="grid-column:1/-1">もっと見る（'+cutN+'／'+L.length+'種類）</button>':"");S_.counts($("#kg"));S_.bars($("#kg"));
  if(cutN)$("#kmore").onclick=function(){ALL3=1;ab3c("もっと見る");grid(false)};
  if(anim&&!RM)$$("#kg .kc").forEach(function(x,i){x.animate([{opacity:0,transform:"translateY(10px)"},{opacity:1,transform:"none"}],{duration:360,delay:i*30,easing:"cubic-bezier(.2,.9,.25,1)",fill:"backwards"})});
  if(anim){var top=$("#sent").getBoundingClientRect().top+scrollY;if(scrollY>top)scrollTo({top:top,behavior:"smooth"})}}
grid(false);S_.bars($("#myx"));
document.addEventListener("click",function(e){var b=e.target.closest(".kc");if(b)openKind(BY[b.dataset.k],b.dataset.o)});
/* 12/9 印が画面の下にある時（開いた直後など）も「貼り付き」になり、上に戻すと一覧が跳ねていた → 印が上へ抜けた時だけ */new IntersectionObserver(function(e){$("#bar").classList.toggle("stuck",!e[0].isIntersecting&&e[0].boundingClientRect.top<0)}).observe($("#sent"));

/* 値段の線（30日） */
function spark(h){if(!h||h.length<3)return "";var mx=Math.max.apply(null,h),mn=Math.min.apply(null,h),r=mx-mn||1,W=100,H=28;
  var pts=h.map(function(v,i){return (i/(h.length-1)*W).toFixed(1)+","+(H-2-(v-mn)/r*(H-4)).toFixed(1)}).join(" ");
  return '<svg class="spk" viewBox="0 0 100 28" preserveAspectRatio="none"><polyline points="'+pts+'"/></svg>'}
/* 11/27 夜の点検「シングルとダブルが一緒・厚みで選べない」→ トイレットペーパーは1つずつに厚みの札（名前に無い物は「厚みの表示なし」） */
/* 12/23 おむつは新生児のテープと大きいパンツが1つの順位に並ぶ → サイズと形の札（名前に無い物は「サイズの表示なし」） */
function omu(n){var z=/新生児|お誕生/.test(n)?"新生児":/ビッグ/.test(n)?"ビッグ":(/(?:^|[^A-Za-z])(LL|XL|S|M|L)(?=サイズ|[\s　0-9〜~（(]|$)/.exec(n.normalize("NFKC"))||[])[1],f=/パンツ/.test(n)?"パンツ":/テープ/.test(n)?"テープ":"";return (z?(/^[A-Z]/.test(z)?z+"サイズ":z):"サイズの表示なし")+(f?"・"+f:"")}
function thick(c,o){if(c.k!=="tp"&&c.k!=="diaper"&&c.k!=="petsheet")return "";var n=o.n||"",t=c.k==="diaper"?omu(n):c.k==="petsheet"?/* 12/27 夜（汐）：薄型と厚型が1つの順位に並び、同じ物に見える */(/厚型|厚手|しっかり超吸収|超厚/.test(n)?"厚型":/薄型|薄手/.test(n)?"薄型":"厚さは商品ページで"):/ダブル/.test(n)?"ダブル":/シングル/.test(n)?"シングル":"厚みの表示なし";return '<span class="sp" style="background:var(--ink);color:var(--bg)">'+t+'</span>'}
function row(c,o,i,eq){/* 12/23 夜 C-4：同じ値段なのに上下に並ぶと優劣があるように見える → 「同じ値段あり」と書く */var d=drop(o);
  return '<a class="of" href="'+esc(o.url)+'" target="_blank" rel="nofollow noopener sponsored" style="--sc:'+SC[o.w]+'"><span class="oi">'+(o.img?'<img src="'+esc(o.img)+'" alt="" loading="lazy">':icon(c.k))+'</span>'+
   '<span class="ot"><span class="sp">'+o.w+'</span>'+thick(c,o)+'<b>'+esc(o.n)+'</b><small>'+esc(o.a)+(o.rc?'・★'+o.av+'（'+o.rc+'件）':"")+'</small>'+(d?'<em class="dr">30日でいちばん安い・'+d+'%下がった</em>':"")+'</span>'+
   '<span class="oprc"><strong>'+yen(o.p)+'</strong><small>'+per(c,o)+' '+yu(o.u)+'</small>'+(eq?'<small>同じ値段あり</small>':'')+'<small class="prl" style="display:block;width:max-content;margin:2px 0 0 auto;padding:0 5px;border:1px solid currentColor;border-radius:4px;font-size:11px;line-height:15px;opacity:.7">PR</small></span></a>'}
function openKind(c,oi){if(!c)return;/* 12/15 夜の提案（3回目）：「−27%」の札から開くと、先頭が別の最安の商品で、値下がりした物がどれか分からなかった → 札の商品を先頭に、最安は別の段に */var dp=(oi!=null&&oi!=="")?c.o[+oi]:null;if(dp===c.best)dp=null;var one=c.o.length<2,sh=c.sh,b=c.best,mx=0,bf=bfOf(c.k),amz=bf.filter(function(x){return x.w==="Amazon"})[0];
  Object.keys(sh).forEach(function(w){mx=Math.max(mx,sh[w].u)});var on=MY.indexOf(c.k)>=0,d=drop(b);
  var cmp=["楽天","Yahoo!"].map(function(w){var o=sh[w];if(!o)return '<div class="srow no"><span class="sn">'+w+'</span><span class="ssv">今回は見つかりませんでした</span></div>';
     var tie=w!==b.w&&yu(o.u)===yu(b.u);/* 12/17 夜 C-23：紙コップ 2.6円と2.5円を「同じ値段」と出していた（整数に丸めて比べていた）→ 出している値段で比べる */return '<div class="srow'+(w===b.w||tie?" win":"")+'" style="--sc:'+SC[w]+'"><span class="sn">'+w+'</span><i class="sb"><i data-w="'+(o.u/mx).toFixed(3)+'"></i></i><span class="ssv"><b>'+yu(o.u)+'</b>'+(w===b.w?(one?'<em>見つかった1件</em>':'<em>いちばん安い</em>'):tie?'<em>いちばん安い（同じ値段）</em>':'<em>+'+yu(o.u-b.u)+'</em>')+'</span></div>'}).join("")+
   '<a class="srow amz" style="--sc:'+SC.Amazon+'" href="'+esc(amz?amz.url:amzUrl(c))+'" target="_blank" rel="nofollow noopener sponsored"><span class="sn">Amazon</span><span class="ssv">'+(amz?'<b>'+esc(amz.p)+'</b><em>ブラックフライデー・'+esc(amz.n)+'</em>':'<b class="lk">値段を見る ›</b><em>Amazonは値段を自動で調べられないため、検索が開きます</em>')+'</span></a>';
  S_.sheet('<div class="bd kw"><div class="lb"><span class="g">'+per(c,b)+(one?'の値段</span><span>くらべる相手はまだありません</span>':'で比べています</span><span>'+c.o.length+'件から</span>')+'</div>'+
   '<h2><span class="ki">'+icon(c.k)+'</span>'+esc(c.nm)+'</h2>'+
   '<section class="pc"><h3>'+(one?'お店の値段':'お店ごとのいちばん安い値段')+'<small>'+per(c,b)+'・送料込み・'+when(D.at)+' に調べた</small></h3><div class="cmpS">'+cmp+'</div></section>'+
   (dp?'<section class="best" style="--sc:'+SC[dp.w]+'"><div class="bt"><span class="sp">'+dp.w+'</span><span class="cr2">値下がりした物（30日でいちばん安い・'+drop(dp)+'%下がった）</span></div>'+
   '<div class="bb">'+(dp.img?'<img src="'+esc(dp.img)+'" alt="">':'')+'<div><b>'+esc(dp.n)+'</b><small>'+esc(dp.a)+'・'+esc(dp.s||"")+'</small></div></div>'+
   '<div class="bp"><div><small>値段（送料込み）</small><strong>'+Math.round(dp.p).toLocaleString("ja-JP")+'円</strong></div><div><small>'+per(c,dp)+'</small><strong>'+yu(dp.u)+'</strong></div></div>'+
   (dp.h?'<div class="hs"><small>この商品の30日の値段</small>'+spark(dp.h)+'</div>':"")+
   '<a class="go" href="'+esc(dp.url)+'" target="_blank" rel="nofollow noopener sponsored">'+dp.w+'でこの商品を見る<small class="prl" style="display:inline-block;margin-left:6px;padding:0 5px;border:1px solid currentColor;border-radius:4px;font-size:10px;line-height:15px;opacity:.75;font-weight:600">PR</small></a></section>':"")+
   '<section class="best" style="--sc:'+SC[b.w]+'"><div class="bt"><span class="sp">'+b.w+'</span><span class="cr2">'+(dp?'いちばん安い（別の商品）':one?'見つかった1件':'いちばん安い')+'</span></div>'+
   '<div class="bb">'+(b.img?'<img src="'+esc(b.img)+'" alt="">':'')+'<div><b>'+esc(b.n)+'</b><small>'+esc(b.a)+'・'+esc(b.s||"")+'</small>'+(b.rc?'<small>★'+b.av+'（'+b.rc+'件のレビュー）</small>':"")+'</div></div>'+
   '<div class="bp"><div><small>値段（送料込み）</small><strong><span data-n="'+b.p+'" data-f="1">0</span>円</strong></div><div><small>'+per(c,b)+'</small><strong>'+yu(b.u)+'</strong></div></div>'+
   (b.h?'<div class="hs"><small>この30日の値段'+(d?'・<b class="up">いまがいちばん安い（'+d+'%下がった）</b>':'')+'</small>'+spark(b.h)+'</div>':"")+
   '<a class="go" href="'+esc(b.url)+'" target="_blank" rel="nofollow noopener sponsored">'+b.w+'で見る<small class="prl" style="display:inline-block;margin-left:6px;padding:0 5px;border:1px solid currentColor;border-radius:4px;font-size:10px;line-height:15px;opacity:.75;font-weight:600">PR</small></a></section>'+
   (bf.length?'<section class="pc"><h3>ブラックフライデー<small>11/25 1:59まで</small></h3>'+bf.map(function(x){return '<a class="of" href="'+esc(x.url)+'" target="_blank" rel="nofollow noopener sponsored" style="--sc:'+(SC[x.w]||"#888")+'"><span class="ot"><span class="sp">'+x.w+'</span><b>'+esc(x.n)+'</b><small>'+esc(x.q||"")+(x.cp?'・'+esc(x.cp):"")+'</small></span><span class="oprc"><strong>'+esc(x.p)+'</strong></span></a>'}).join("")+'</section>':"")+
   (one?'':'<section class="pc"><h3>安い順にぜんぶ<small>'+per(c,b)+'が安い順</small></h3><div class="ofs">'+c.o.map(function(o,i){return row(c,o,i,c.o.some(function(x,j){return j!==i&&yu(x.u)===yu(o.u)}))}).join("")+'</div></section>')+
   '<div class="acts"><button class="pr" id="myb">'+(on?"★ いつもの物から外す":"☆ いつもの物にする")+'</button></div>'+
   '<p class="cr">'+when(D.at)+' に調べた値段です。お店で変わることがあります。同じ量あたりの値段は、送料込みの値段を量で割っています。お店へのリンクは広告（PR）です。</p></div>',null,function(box){
    $("#myb",box).onclick=function(){var i=MY.indexOf(c.k);if(i>=0)MY.splice(i,1);else MY.unshift(c.k);saveMy();myBox();S_.bars($("#myx"));this.textContent=MY.indexOf(c.k)>=0?"★ いつもの物から外す":"☆ いつもの物にする"}})}
function openDrop(){var L=[];D.cats.forEach(function(c){c.o.forEach(function(o){var d=drop(o);if(d)L.push([c,o,d])})});L.sort(function(a,b){return b[2]-a[2]});
  S_.sheet('<div class="bd kw"><div class="lb"><span class="g">楽天で毎日調べている値段から</span></div><h2>30日でいちばん安い物</h2>'+
   '<p class="lead2">この30日に調べた中で、いまの値段がいちばん安く、3%以上下がった物です。</p><div class="ofs">'+
   (L.length?L.map(function(x){return row(x[0],x[1])}).join(""):'<p class="cr">いまはありません。</p>')+'</div><p class="cr">'+when(D.at)+' に調べた値段です。お店へのリンクは広告（PR）です。</p></div>')}

S_.onNav(function(a){if(a==="find"){S_.navCur("find");scrollTo({top:0,behavior:"smooth"});setTimeout(function(){q.focus()},350)}
  else if(a==="drop"){openDrop()}
  else if(a==="my"){S_.navCur("my");var t=$("#myx");if(t.innerHTML){scrollTo({top:t.getBoundingClientRect().top+scrollY-10,behavior:"smooth"})}
    else S_.sheet('<div class="bd kw"><h2>いつもの物</h2><p class="lead2">品物を開いて「☆ いつもの物にする」を押すと、ページの上に並びます。いつも買う物の値段を、開いてすぐ見比べられます。保存はこの端末だけです。</p></div>')}});

/* 新しい値段を取りに行く（ページに入れた物より新しければ差し替える） */
if(D.live&&window.fetch)fetch(D.live,{cache:"no-cache"}).then(function(r){return r.ok?r.json():null}).then(function(n){
  if(!n||!n.cats||n.made<=D.made)return;["at","made","cats","bf","bfEnd"].forEach(function(k){D[k]=n[k]});if(n.groups&&n.groups.length){D.groups=n.groups;segs()}if(n.ic)Object.keys(n.ic).forEach(function(k){D.ic[k]=n.ic[k]});BY={};D.cats.forEach(function(c){BY[c.k]=c});ST=stat();head();bfBox();myBox();grid(false);S_.bars($("#myx"))}).catch(function(){});
/* 今までの /okaimono?k=water などから来た人は、その品物をすぐ開く */
var K0=new URLSearchParams(location.search).get("k");if(K0&&BY[K0])setTimeout(function(){openKind(BY[K0])},300);
S_.ready();
})();
