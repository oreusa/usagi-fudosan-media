/* 1/2 長い片仮名の題が「スタンプラリ／ー」「イルミネー／ション」と途中で折れていた → 言葉の切れ目（イルミネーション・スタンプラリーなどの前）に折れてよい印を入れる */
window.KTW=window.KTW||function(h){return String(h).replace(/(\d{4})[-－](?=\d)/g,"$1-\u2060").replace(/([゠-ヿ一-龥々])(?=(?:イルミネーション|スタンプラリー|ナイトラリー|イルミナージュ|スカイツリー|フェスティバル|フェスタ|ライトアップ|コレクション|ミュージアム|マーケット|ガーデンプレイス|ガーデン|コンサート|クリスマス|バレンタイン|ショコラ|チョコレート|プロジェクト|ワールド|センター|スケート|パーク|ホール|ワークショップ|ショップ|キャンペーン|アトラクション|ステーション|プラネタリウム|オーケストラ|アイスリンク|プレイス|ミッドタウン|カーニバル|フェア|バザール|キャンドル|シアター|サーカス|アリーナ|タワー|マラソン|ウォーク|ハイキング|セレクション|ギャラリー|カフェ|スタジオ|レストラン|フライドチキン|ストア|マルシェ)(?![゠-ヿ]))/g,"$1\u200b").replace(/([゠-ヿ]{3})(?=[一-龥]{2})/g,"$1\u200b").replace(/スカイツリータウン/g,"\u200bスカイツリー\u200bタウン").replace(/ららぽーと/g,'\u200b<span class="nw">ららぽーと</span>\u200b').replace(/ナンバーワン/g,'\u200b<span class="nw">ナンバーワン</span>')};
/* 新しいHP：関西おでかけ。役目＝行きたい所がすぐ見つかる。こだわり＝ストーリー・写真・扇のカード。 */
(function(){
"use strict";
var S_=window.SHIN,$=S_.$,$$=S_.$$,el=S_.el,esc=S_.esc,TD=S_.TD,diff=S_.diff,md=S_.md,dd=S_.dd,RM=S_.RM,D=S_.data;
var dow=dd(TD).getUTCDay(),SAT=new Date(dd(TD).getTime()+((6-dow+7)%7)*864e5).toISOString().slice(0,10),SUN=new Date(dd(SAT).getTime()+864e5).toISOString().slice(0,10);
if(dow===0){SAT=TD;SUN=TD}
var G={art:["ART","#3B5BA5","#EEF1F8","アート・展示"],light:["LIGHT","#B7862A","#F8F2E6","光・イルミ"],koyo:["KOYO","#C0532B","#F9EEEA","紅葉"],flower:["FLOWER","#C2557A","#F9EDF2","花"],fes:["MATSURI","#B23A2E","#F8ECEB","まつり"],quest:["NAZOTOKI","#5B4B8A","#F0EEF6","謎とき"],play:["PLAY","#2E8B6E","#EAF4F0","あそぶ"],spot:["SPOT","#2F7D9A","#EAF3F6","スポット"],food:["FOOD","#C9702A","#FAF0E7","グルメ"],animal:["ANIMAL","#6F7F33","#F1F3E8","いきもの"],xmas:["XMAS","#2F7A4F","#EAF4EE","クリスマス"],hallo:["HALLOWEEN","#B45F1F","#FAEFE6","ハロウィン"],shop:["MARKET","#8A6A3F","#F5F0E8","マーケット"],hatsu:["HATSUMODE","#A23B3B","#F7ECEC","初詣"]};
var RG=S_.reg,PREF=RG.pref,PG=D.page||{};
/* 11/20 20:20 owner「いいと思う」→ 新しい地図と一覧をふだんの形に（?map2=0 でこの端末だけ前の形に戻せる） */
var M2=true;try{var _m=location.search.match(/[?&]map2=([01])/);if(_m)localStorage.setItem("tn_map2",_m[1]);M2=localStorage.getItem("tn_map2")!=="0"}catch(e){}
/* 見本：府県を選んだら覚える（おでかけの一覧だけ。府県のページ・イルミ・紅葉は覚えない） */
var PK="tn_odp_"+RG.n,REM=M2&&!PG.p&&!PG.st&&!PG.h1;
var IT=D.items.filter(function(x){return x.e>=TD}).map(function(x,i){x.i=i;x.st=x.s<=TD?"now":"up";x.sh=x.st==="now"&&S_.shut?S_.shut(x):"";x.left=diff(TD,x.e);x.g=G[x.k]||G.spot;return x});
var BYI={};IT.forEach(function(x){BYI[x.i]=x});
function avg(b){try{var h=Uint8Array.from(atob(b),function(c){return c.charCodeAt(0)}),hd=h[0]|h[1]<<8|h[2]<<16,l=(hd&63)/63,p=((hd>>6)&63)/31.5-1,q=((hd>>12)&63)/31.5-1,bb=l-2/3*p,r=(3*l-bb+q)/2,g=r-q;
  var f=function(v){return Math.round(255*Math.max(0,Math.min(1,v)))};return "rgb("+f(r)+","+f(g)+","+f(bb)+")"}catch(e){return ""}}
function img(x){return "/assets/ph/"+x.im}
/* 12/2 owner「画像の読み込み遅い・画質は良く」：小さな枠は表示の3倍の細かさの小さい版（/assets/ph/m/ 幅720）、無ければ元の写真 */function sm(x){return x.im.indexOf("/")>=0?px(img(x)):"/assets/ph/m/"+x.im}/* 12/10 owner「画像の読み込み遅い」：PR TIMES の発表の絵（prcdn.freetls.fastly.net/release_image）は幅2000px・約200KBのまま出ていた（表示は幅108〜232）→ PR TIMES の幅の指定で720に */function px(u){return /\/release_image\//.test(u)&&/[?&]width=/.test(u)?u.replace(/width=\d+/,"width=720").replace(/height=\d+/,"height=720"):u}/* 12/9 輪の丸は小さいので短い辺240の版（ph/s/）・無ければ m→元 */function ss(x){return x.im.indexOf("/")>=0?img(x):"/assets/ph/s/"+x.im}
function tile(x){return '<div class="tile'+(x.k==="light"||x.k==="xmas"?" yoru":"")+'" style="--gc:'+x.g[1]+';--gt:'+x.g[2]+'"><svg viewBox="0 0 24 24">'+(D.icons[x.k]||D.icons.spot||"")+'</svg><b>'+x.g[3]+'</b></div>'}
/* 11/24 夜：開く日だけの催し（希望が丘キッチンカー 11/14・15・28・29）が「11/29まで」だけで毎日やっているように読めた → 次に開く日を出す */
function nx(x){if(!/^\d{4}-\d\d-\d\d(,\d{4}-\d\d-\d\d)*$/.test(x.dy||""))return "";var L=x.dy.split(",").filter(function(d){return d>=TD});return L[0]===TD?"":(L[0]||"")}
function wdj(d){return "日月火水木金土".charAt(new Date(d+"T00:00:00Z").getUTCDay())}
function lt(x){if(x.sh==="休みの日"&&nx(x)){var n0=diff(TD,nx(x));return '<span class="lt">'+(n0<=1?"次はあした":"次は"+md(nx(x)))+'</span>'}if(x.sh)return '<span class="lt sh">'+(x.sh==="休みの日"?"きょうはお休み":"きょうは休館")+'</span>';if(x.st==="up"){var n=diff(TD,x.s);return '<span class="lt">'+(n<=1?"あした":n+"日後")+(x.s===x.e?"":"から")+'</span>'}
  if(x.left===0)return '<span class="lt">きょうまで</span>';if(x.left<=7)return '<span class="lt">あと'+x.left+'日</span>';return '<span class="lt now">開催中</span>'}
/* 12/20 owner「やって」（カードに市と時間）：市は府県のあとの市区町村まで・時間は最初の「10:00〜17:00」の形だけ短く */function city(x){if(!x.a||x.a===x.v)return "";var a=x.a.replace(/\s/g,"");if(x.p&&a.indexOf(x.p)===0&&/^[都道府県]/.test(a.slice(x.p.length)))a=a.slice(x.p.length+1);var m=/^(.{1,6}?郡)?(.{1,5}?市|.{1,5}?[区町村])/.exec(a);return m?m[2]:""}function hm(x){if(/平日|[月火水木金][〜～][火水木金土]|[月火水木金]曜/.test(x.h||"")&&/土|日祝|休日/.test(x.h)&&(x.h.match(/\d{1,2}:\d{2}\s*[-〜~～]/g)||[]).length>1)return "曜日で時間が違う";var m=/(\d{1,2}:\d{2})\s*[-〜~～]\s*(\d{1,2}:\d{2})/.exec(x.h||"");return m?m[1]+"〜"+m[2]:""}
function when(x){if(x.dy&&/^\d{4}-/.test(x.dy)){var A=x.dy.split(","),L=A.filter(function(d){return d>=TD});if(L.length&&L.length<=6&&A[A.length-1]===x.e)return L.map(md).join("・")+"のみ"}return x.st==="up"?md(x.s)+(x.s===x.e?"":"から"):md(x.e)+(x.s===x.e?"":"まで")}
var Q=new URLSearchParams(location.search),S={p:Q.get("p")||PG.p||"",w:Q.get("w")||"now",g:Q.get("g")||"",n:24};
if(REM&&!Q.get("p")){try{var _rp=localStorage.getItem(PK);if(_rp&&PREF.indexOf(_rp)>=0)S.p=_rp}catch(e){}}
function saveQ(){var u=new URLSearchParams(location.search);["p","w","g"].forEach(function(k){if(S[k]&&!(k==="w"&&S[k]==="now"))u.set(k,S[k]);else u.delete(k)});
  history.replaceState(history.state,"",location.pathname+(u.toString()?"?"+u:""))}
/* 11/20 owner「他社より確実に上」：どのカードにも♡。押した物は「♡ 残した」で見返せる（この端末にだけ残る） */
var HK="tn_hv",HV={};try{HV=JSON.parse(localStorage.getItem(HK)||"{}")}catch(e){}
function hvKey(x){return x.o||x.t}
/* 一言と同じ書き出しの「場所」は2回同じ文になるので、場所の行は地域にする */
function vnOf(x){var v=x.v||x.a||"";if(x.hk&&v.slice(0,5)===x.hk.slice(0,5))return x.a&&x.a!==v?x.a:"";return v}
function hvSave(){try{localStorage.setItem(HK,JSON.stringify(HV))}catch(e){}}
var HVI='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.5 2.7c0 5.6-7.5 10.2-7.5 10.2z"/></svg>';
function inW(x,w){if(w==="now")return x.st==="now";if(w==="end")return x.st==="now"&&x.left<=7;if(w==="td")return x.st==="now"&&x.left===0;if(w==="new")return x.st==="up"&&diff(TD,x.s)<=7;if(w==="we")return [SAT,SUN].some(function(d){return x.s<=d&&x.e>=d&&!(S_.shut&&S_.shut(x,d))});/* 12/23 土日とも休みの催しは「今週末」に出さない */return x.st==="up"}
function base(x){if((PG.free||Q.get("c")==="free")&&!x.f)return false;/* 12/21 夜の UI/UX：?c=free を開いても有料のイルミが出ていた → URL の「無料」も効かせる */if(S.g==="_hv")return !!HV[hvKey(x)]&&(!S.p||x.p===S.p);if(S.p&&x.p!==S.p)return false;if(S.g&&x.k!==S.g)return false;return true}
function wCounts(){var c={now:0,we:0,end:0,up:0,td:0,new:0};IT.forEach(function(x){if(!base(x))return;for(var w in c)if(inW(x,w))c[w]++});return c}
function pick(){return IT.filter(function(x){return base(x)&&inW(x,S.w)}).sort(function(a,b){
  if(!!a.sh!==!!b.sh)return a.sh?1:-1;/* 11/24 きょう休館の所は下へ */
  if(S.w==="up"||S.w==="new")return a.s<b.s?-1:a.s>b.s?1:0;if(S.w==="end"||S.w==="td")return a.e<b.e?-1:a.e>b.e?1:0;
  var pa=(a.im?0:3)-(a.ok||0),pb=(b.im?0:3)-(b.ok||0);if(pa!==pb)return pa-pb;if((b.pp||0)!==(a.pp||0))return (b.pp||0)-(a.pp||0);return a.e<b.e?-1:a.e>b.e?1:0})}
/* 12/23 滋賀のページに「146件 きょう開いている」と関西ぜんぶの数が出ていた → 府県のページはその府県だけ数える */function NP(x){return !PG.p||x.p===PG.p}
var nNow=IT.filter(function(x){return NP(x)&&x.st==="now"&&!x.sh}).length;/* 12/14 夜の競合UI/UX調べ：きょう休館の所は数に入れない（12/21 名前を「きょう開いている」に：タブ・ホームの「開催中」は休館も入れた数で、同じ名前で126と131が並んでいた） */
var nEnd=IT.filter(function(x){return NP(x)&&x.st==="now"&&x.left<=7}).length,nTd=IT.filter(function(x){return NP(x)&&x.st==="now"&&x.left===0}).length,
 nWe=IT.filter(function(x){return NP(x)&&inW(x,"we")}).length,nNew=IT.filter(function(x){return NP(x)&&x.st==="up"&&diff(TD,x.s)<=7}).length,DT=dd(TD),EN=["SUNDAY","MONDAY","TUESDAY","WEDNESDAY","THURSDAY","FRIDAY","SATURDAY"][DT.getUTCDay()];
var T1=nTd?["きょうまで",nTd,"td"]:["7日以内に始まる",nNew,"new"];
S_.main.innerHTML='<div class="wrap"><section class="hero"><h1 class="h1t">'+esc(PG.h1||RG.n+"のおでかけ・イベント")+'</h1><p class="h1p">'+esc(PG.sub||RG.pfs)+'</p>'+
 '<p class="dl">'+(DT.getUTCMonth()+1)+'月'+DT.getUTCDate()+'日（'+"日月火水木金土"[DT.getUTCDay()]+'）<span>きょう開いている <b data-n="'+nNow+'">0</b>件</span></p>'+
 '</section>'+
 (PG.top?'<section class="ptop" style="margin:16px 0 6px;padding:14px 16px;border:1px solid rgba(128,128,128,.35);border-radius:8px"><h2 style="font-size:16px;font-weight:700;margin:0 0 8px;letter-spacing:.02em">'+esc(PG.top.h)+'</h2>'+(PG.top.r||[]).map(function(r){return '<p style="display:flex;gap:10px;margin:4px 0;font-size:14px;line-height:1.6"><span style="flex:none;width:5.5em;font-size:12px;opacity:.7;padding-top:1px">'+esc(r[0])+'</span><b style="font-weight:700">'+esc(r[1])+'</b></p>'}).join('')+(PG.top.n?'<p style="font-size:13px;line-height:1.8;margin:8px 0 0;opacity:.85">'+esc(PG.top.n)+'</p>':'')+(PG.top.u||[]).map(function(u){return '<a href="'+esc(u[1])+'" target="_blank" rel="noopener" style="display:inline-block;margin:8px 14px 0 0;font-size:13px;color:inherit">'+esc(u[0])+'</a>'}).join('')+'</section>':'')+
 ''+(document.documentElement.classList.contains("lk-kn")?'<p class="knlb">写真で見る</p>':'')+'<div class="st" id="st"></div><div class="sec"><h2>今週末のおすすめ</h2><small id="fno"></small></div></div>'+
 '<div class="fan" id="fan"></div>'+
 '<div class="wrap">'+(M2?'':'<div class="tiles qk"><button data-w="'+T1[2]+'"><small>'+T1[0]+'</small><b data-n="'+T1[1]+'">0</b><i>→</i></button><button data-w="end"><small>7日以内に終わる</small><b data-n="'+nEnd+'">0</b><i>→</i></button><button data-w="we"><small>この週末に行ける</small><b data-n="'+nWe+'">0</b><i>→</i></button></div>')+'<div id="sent"></div><div class="bar'+(M2?' m2b':'')+'" id="bar"><div class="seg'+(M2?' fit':'')+'" id="seg"></div><div class="chips" id="chips"></div></div>'+
 (M2?'<div class="wt" id="wt" role="tablist"></div><div class="cnt m2cnt"><h3 id="ch"></h3><button class="tomap" id="tomap"><svg viewBox="0 0 24 24"><path d="M9 4.5 3.5 6.6v13l5.5-2.1 6 2.1 5.5-2.1v-13L15 6.6z"/><path d="M9 4.5v13M15 6.6v13"/></svg>地図で見る</button></div>':'<div class="cnt"><h3 id="ch"></h3><small id="cs"></small></div>')+'<div class="grid" id="grid"></div><div id="mr"></div>'+(PG.pr?'<aside class="prb" style="margin:26px 0 0;padding:14px 16px;border:1px solid rgba(128,128,128,.35);border-radius:8px"><small style="display:block;font-size:11px;letter-spacing:.12em;opacity:.7;margin-bottom:6px">'+esc(PG.pr.h)+'</small><a href="'+esc(PG.pr.u)+'" target="_blank" rel="nofollow noopener sponsored" data-k="一覧｜宿 楽天" style="display:block;font-weight:700;font-size:15px;color:inherit">'+esc(PG.pr.t)+' →</a>'+(PG.pr.n?'<p style="font-size:12px;opacity:.75;margin:6px 0 0">'+esc(PG.pr.n)+'</p>':'')+'</aside>':"")+'</div>'+
 '<div class="sv" id="sv"><div class="bars"></div><div class="hd"><img data-logo src="/assets/logo-s.png?v=2" alt=""><span></span><button aria-label="閉じる">×</button></div><div class="fr"></div><div class="tx"></div><i class="tp l"></i><i class="tp r"></i></div>';
S_.counts(S_.main);
if(!M2)$(".tiles").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;S.w=b.dataset.w;S.n=24;sync();go(true);var top=$("#sent").getBoundingClientRect().top+scrollY;scrollTo({top:top,behavior:"smooth"})});

/* ストーリー（虹の輪のまま。見た印は前と同じ hx_seen に残す） */
/* 11/21 丸の表紙は中身に合う写真（イルミ＝夜の写真・紅葉＝赤や橙の写真）を先に *//* 11/21 中身と写真が合わない（イルミなのに昼の写真・紅葉なのに緑）は今週の顔の後ろへ */function MM(x){return (x.k==="light"&&!x.nt)||(x.k==="koyo"&&!x.wm)?1:0}function TH(t,x){return t==="イルミ"?(x.nt?1:0):t==="紅葉"?(x.wm?1:0):0}
var ST=(PG.st==="pref"?PREF.map(function(p){return [p,function(x){return x.p===p&&x.st==="now"}]}).concat([["無料",function(x){return x.f}],["これから",function(x){return x.st==="up"}]]):[["週末に行く",function(x){return x.s<=SUN&&x.e>=SAT}],["まもなく終了",function(x){return x.st==="now"&&x.left<=10}],["イルミ",function(x){return x.k==="light"}],["紅葉",function(x){return x.k==="koyo"}],["アート",function(x){return x.k==="art"}],["子どもと",function(x){return x.k==="play"||x.k==="animal"}],["雨の日も",function(x){/* 12/5 屋根の下の所だけ（美術館・博物館・水族館・ホールなど） */return x.k!=="koyo"&&x.k!=="flower"&&x.k!=="light"&&/美術館|博物館|水族館|ミュージアム|科学館|プラネタリウム|館内|ホール|ドーム|屋内|室内|ギャラリー|記念館|資料館|文学館/.test((x.v||"")+" "+(x.t||""))&&!/公園|広場|庭園|屋外|河川敷|ストリート|通り|テラス|ガーデン|牧場|農園|山頂|海岸|ビーチ|港/.test((x.v||"")+" "+(x.t||""))/* 12/14 夜の競合調べ（いこーよ「完全室内」）：屋外の会場が混ざらないように */}],["無料",function(x){return x.f}],["近日開始",function(x){return x.st==="up"&&diff(TD,x.s)<=21}]])
 .map(function(s){var l=(PG.p?IT.filter(function(x){return x.p===PG.p}):IT)/* 1/2 栃木や群馬のページの丸に、東京や横浜の写真が並んでいた → その県の物だけ */.filter(s[1]).sort(function(a,b){return (a.im?0:1)-(b.im?0:1)||TH(s[0],b)-TH(s[0],a)||(b.ok||0)-(a.ok||0)||(b.vb||0)-(a.vb||0)});return {t:s[0],l:l,f:s[1]}}).filter(function(s){return s.l.length>=2});
/* 11/21 丸の表紙：同じ写真を2つの丸に使わない（観覧車が2回出ていた）・一番きれいな写真を表紙に */(function(){var u={};ST.forEach(function(s){var k=-1;s.l.forEach(function(x,j){if(k<0&&x.im&&!u[x.im])k=j});if(k>0){var c=s.l.splice(k,1)[0];s.l.unshift(c)}s.dup=k<0;if(s.l[0].im)u[s.l[0].im]=1;s.l=s.l.slice(0,10)});/* 1/2 滋賀のページで彦根城の写真が丸に3つ並んでいた → 別の写真を10件より後ろからも探し、無ければその丸は出さない */var q=ST.filter(function(s){return !s.dup||!s.l[0].im});if(q.length>=3)ST=q})();
/* 1/2 写真の無い丸（色だけの玉）が並んでいた → 写真のある丸が3つ以上ある時は、写真のある物だけ出す */(function(){var q=ST.filter(function(s){return s.l[0].im});if(q.length>=3||PG.p)ST=q.length>=2?q:[]})();if(!ST.length){var _s0=$("#st"),_k0=document.querySelector(".knlb");if(_s0)_s0.style.display="none";if(_k0)_k0.style.display="none"}
$("#st").innerHTML=ST.map(function(s,i){var c=s.l[0];return '<button data-s="'+i+'"><span class="rg">'+(c.im?'<img src="'+ss(c)+'" onerror="if(this.src.indexOf(\'/ph/s/\')>0)this.src=this.src.replace(\'/ph/s/\',\'/ph/m/\');else{this.onerror=null;this.src=this.src.replace(\'/ph/m/\',\'/ph/\')}" alt="" '+(i<6?'fetchpriority="high"':'loading="lazy"')+' decoding="async" style="background:linear-gradient(135deg,#F2EEF8,'+(c.g&&c.g[1]||"#E6E0F0")+')">':'<span class="ph" style="display:block;background:radial-gradient(circle at 30% 25%,#fff8,transparent 55%),linear-gradient(135deg,'+((RG.fl&&RG.fl[s.t])||"#F2EEF8")+','+((RG.pc&&RG.pc[s.t])||c.g[1])+')"></span>')+'</span><span>'+esc(s.t)+'</span></button>'}).join("");
var sv=$("#sv"),svS=null,svI=0,svA=null;
function svShow(){var s=ST[svS],x=s.l[svI];$(".hd span",sv).textContent=s.t+(s.zen||"")+"　"+(svI+1)+"/"+s.l.length;
  $(".bars",sv).innerHTML=s.l.map(function(_,i){return '<i><b style="transform:scaleX('+(i<svI?1:0)+')"></b></i>'}).join("");
  /* 12/2 owner「ストーリー画質悪い・読み込み遅い」：横長の写真を縦の画面いっぱいに引きのばしていた（3倍以上）→ 写真はそのままの形で真ん中、まわりは同じ写真をぼかして敷く。次の2枚は先に読む */
  var fr=$(".fr",sv);fr.style.background=x.th?avg(x.th):"#111";fr.innerHTML=x.im?'<img class="bg" src="'+img(x)+'" alt="" aria-hidden="true"><img class="fg" src="'+img(x)+'" alt="" decoding="async">':tile(x);
  var fg=$(".fg",fr);if(fg){if(fg.complete)fg.classList.add("ok");else fg.onload=function(){fg.classList.add("ok")}}
  for(var k=1;k<=2;k++){var nq=s.l[svI+k];if(nq&&nq.im){var pi=new Image();pi.src=img(nq)}}
  $(".tx",sv).innerHTML='<span class="tag" style="--gc:'+x.g[1]+'">'+x.g[3]+'</span><h3>'+KTW(esc(x.t))+'</h3><p>'+esc(x.hk||x.v||x.a)+(city(x)&&(x.hk||x.v||x.a||"").indexOf(city(x))<0?'・'+esc(city(x)):'')+'<br>'+when(x)+(hm(x)?'　'+hm(x):'')+'</p><button data-i="'+x.i+'">くわしく見る</button>';
  try{var se=JSON.parse(localStorage.getItem("hx_seen")||"{}");se[x.t]=TD;localStorage.setItem("hx_seen",JSON.stringify(se))}catch(e){}
  if(svA)svA.cancel();var b=$$(".bars b",sv)[svI];svA=b.animate([{transform:"scaleX(0)"},{transform:"scaleX(1)"}],{duration:5200,fill:"forwards"});svA.onfinish=function(){svGo(1)}}
function svGo(d){var n=svI+d;if(n<0){if(svS>0){svGrp(-1);return}n=0}if(n>=ST[svS].l.length){if(svS<ST.length-1){svGrp(1);return}svClose();return}svI=n;svShow()}
/* 11/21 ストーリー：最後まで見たら次の輪へ・横にはらうと前後の輪へ（インスタと同じ） */function svGrp(d){var g=svS+d;if(g<0||g>=ST.length){if(d>0)svClose();return}svS=g;svI=0;svPick(g);svShow()}
/* 12/6 全部押す点検：#app（z-index:1）の中にいたため、下へ動かした後に開くと上の題の帯が「×」にかぶり閉じられなかった→開く時に body の直下へ。PC は Esc で閉じ・←→で前後 *//* 12/19 夜「雨の日も行ける所が県の選択を引き継がない（埼玉→茨城・滋賀→大阪）」：輪を開く時、府県を選んでいればその府県だけにする。0件の時は全域のままで、題に「〇〇は0件・全域」と書く */
function svPick(i){var s=ST[i];if(!s||!s.f)return;if(!s.l0)s.l0=s.l;s.zen="";
  if(S.p&&PG.st!=="pref"){var l=IT.filter(function(x){return x.p===S.p&&s.f(x)}).sort(function(a,b){return (a.im?0:1)-(b.im?0:1)||(b.ok||0)-(a.ok||0)}).slice(0,10);s.l=l.length?l:s.l0;s.zen=l.length?"（"+S.p+"）":"（"+S.p+"は0件・"+RG.n+"全域）"}else s.l=s.l0}
function svOpen(i){if(sv.parentNode!==document.body)document.body.appendChild(sv);svS=i;svI=0;svPick(i);sv.classList.add("op");document.body.style.overflow="hidden";svShow()}
function svClose(){if(svA)svA.cancel();sv.classList.remove("op");document.body.style.overflow=""}
$("#st").addEventListener("click",function(e){var b=e.target.closest("button");if(b)svOpen(+b.dataset.s)});
$(".tp.l",sv).onclick=function(){svGo(-1)};$(".tp.r",sv).onclick=function(){svGo(1)};$(".hd button",sv).onclick=svClose;addEventListener("keydown",function(e){if(!sv.classList.contains("op"))return;if(e.key==="Escape")svClose();else if(e.key==="ArrowRight")svGo(1);else if(e.key==="ArrowLeft")svGo(-1)});
/* 12/20 owner「やって」（戻った時の位置）：ストーリーから「くわしく見る」を開いて閉じたら、同じ輪の同じ1枚に戻る */var svBk=null;$(".tx",sv).addEventListener("click",function(e){var b=e.target.closest("button[data-i]");if(b){svBk={s:svS,i:svI};svClose();openItem(BYI[b.dataset.i])}});
(function(){var shE=document.getElementById("sh");if(!shE||!window.MutationObserver)return;new MutationObserver(function(){if(!svBk||shE.classList.contains("op"))return;var k=svBk;svBk=null;if(sv.parentNode!==document.body)document.body.appendChild(sv);svS=k.s;svI=Math.min(k.i,ST[k.s].l.length-1);sv.classList.add("op");document.body.style.overflow="hidden";svShow()}).observe(shE,{attributes:true,attributeFilter:["class"]})})();
var sy0=null,sx0=null,svT=0;sv.addEventListener("touchstart",function(e){sy0=e.touches[0].clientY;sx0=e.touches[0].clientX;svT=Date.now();if(svA)svA.pause()},{passive:true});
sv.addEventListener("touchend",function(e){var t=e.changedTouches[0],dy=t.clientY-(sy0||0),dx=t.clientX-(sx0||0);if(dy>90&&Math.abs(dy)>Math.abs(dx))svClose();else if(Math.abs(dx)>60&&Math.abs(dx)>Math.abs(dy))svGrp(dx<0?1:-1);else if(svA)svA.play()},{passive:true});

/* 今週の顔（扇のように重なり、めくると立体で回る） */
var FAN=IT.filter(function(x){return x.im&&x.s<=SUN&&x.e>=TD}).sort(function(a,b){return (b.hr?1:0)-(a.hr?1:0)||(a.lo?1:0)-(b.lo?1:0)||(b.ok||0)-(a.ok||0)||MM(a)-MM(b)||((b.vb||0)>8?1:0)-((a.vb||0)>8?1:0)||(b.pp||0)-(a.pp||0)||(b.hk?1:0)-(a.hk?1:0)||((a.i*7919+S_.seed)%97)-((b.i*7919+S_.seed)%97)}).slice(0,8);
var fan=$("#fan");
fan.innerHTML='<i class="pad"></i>'+FAN.map(function(x){return '<a class="fc" href="#" data-i="'+x.i+'"><span class="in" style="background-color:'+avg(x.th)+'"><img src="'+img(x)+'" alt="" loading="lazy" decoding="async"><span class="cap"><small>'+x.g[3]+'・'+esc(x.p)+'</small><b>'+KTW(esc(x.t))+'</b><span>'+when(x)+'</span></span></span></a>'}).join("")+'<i class="pad"></i>';
var fcs=$$(".fc",fan),fq=0;
function fanTick(){fq=0;var k=Math.round(fan.scrollLeft/((fcs[0]&&fcs[0].offsetWidth+12)||1));$("#fno").textContent=Math.min(fcs.length,k+1)+" / "+fcs.length}
fan.addEventListener("scroll",function(){if(!fq)fq=requestAnimationFrame(fanTick)},{passive:true});
fanTick();addEventListener("resize",fanTick);
fan.addEventListener("click",function(e){var a=e.target.closest(".fc");if(!a)return;e.preventDefault();openItem(BYI[a.dataset.i],$(".in",a))});

/* 絞り込み */
var setSeg=S_.seg($("#seg"),[["",RG.n]].concat(PREF.map(function(p){return [p,p]})),S.p,function(v){S.p=v;S.n=24;sync();go(true)});
function kinds(){var c={};IT.forEach(function(x){if(!S.p||x.p===S.p)c[x.k]=(c[x.k]||0)+1});return Object.keys(G).filter(function(k){return c[k]})}
/* 11/21 見本 ?kn=1：「いつ」（開催中・今週末・まもなく終了・これから の帯）と「なに」（種類のチップ）が2段に分かれていた → 1行の「何を探す？」に */
var KN=document.documentElement.classList.contains("lk-kn");
/* 12/10 見本 ?ik=1：頭の3段（写真の丸・府県・絞る）を1段に＝府県は絞るの行の頭の選ぶ箱・写真の丸は一覧の下へ */
var IK=false;try{var _q=location.search.match(/[?&]ik=([01])\b/);if(_q){if(_q[1]==="1")localStorage.setItem("tn_ik","1");else localStorage.removeItem("tn_ik")}var _ik=localStorage.getItem("tn_ik");if(_ik===null){/* 12/10 23:25 owner「改悪の可能性も」→ 一覧の頭1段は半分の人だけ（tn_ab）。7日で数をくらべ勝った方を全員に */var _ab=localStorage.getItem("tn_ab");if(_ab!=="0"&&_ab!=="1"){_ab=Math.random()<.5?"1":"0";localStorage.setItem("tn_ab",_ab)}IK=false/* 12/12 23:55 owner「お出かけストーリー消したの？」＝B（写真の丸を一覧の下へ）は見つけにくい → 比べをやめて全員 A（丸は上）。見本は ?ik=1 だけ */}else IK=_ik==="1"}catch(e){}
if(!navigator.webdriver)(function(){var A="一覧比べ"+(IK?"B":"A"),c=function(t){try{window.SHIN_COUNT&&window.SHIN_COUNT("クリック："+A+"｜"+t)}catch(e){}};setTimeout(function(){c("表示")},1500);document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");if(a&&!/^#/.test(a.getAttribute("href")))c(a.hasAttribute("data-i")?"カード":"ほかへ")},true);document.addEventListener("change",function(e){if(e.target.matches&&e.target.matches(".ksel"))c("府県")},true)})();
if(IK){document.documentElement.classList.add("ik1");var _st=$("#st"),_lb=document.querySelector(".knlb"),_mr=$("#mr");if(_st&&_mr){var _w=document.createElement("div");_w.className="ikst";_w.innerHTML='<h3 class="ikh">写真で見る</h3>';_mr.parentNode.insertBefore(_w,_mr.nextSibling);_w.appendChild(_st)}if(_lb)_lb.remove();
 var _cs=document.createElement("style");_cs.textContent="html.ik1 #seg,html.ik1 .wrap>.sec,html.ik1 #fan{display:none!important}html.ik1 .knlb2{display:none}html.ik1 .ksel{appearance:none;-webkit-appearance:none;font:600 14px/1 var(--sans,system-ui);padding:9px 30px 9px 14px;border-radius:999px;border:1px solid var(--line,rgba(128,128,128,.35));background:var(--card,#fff) url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M6 9l6 6 6-6' fill='none' stroke='%23888' stroke-width='2'/%3E%3C/svg%3E\") no-repeat right 10px center/14px;color:inherit;flex:none;margin-right:6px}html.ik1 .ikst{margin:28px 0 8px}html.ik1 .ikh{font-size:15px;margin:0 0 10px}";document.head.appendChild(_cs)}
function drawKn(){var c={};IT.forEach(function(x){if((!S.p||x.p===S.p)&&inW(x,"now"))c[x.k]=(c[x.k]||0)+1});
  var ks=Object.keys(G).filter(function(k){return c[k]}).sort(function(a,b){return ((b==="light"||b==="koyo")?999:0)+c[b]-((a==="light"||a==="koyo")?999:0)-c[a]}).slice(0,4);if(ks.length<2)ks=[];
  var nh=Object.keys(HV).length,o=[["","now","すべて"],["","we","今週末"],["","end","まもなく終了"]].concat(ks.map(function(k){return [k,"now",G[k][3]]}));
  $("#chips").style.display="";
  $("#chips").innerHTML='<span class="knlb2">一覧を絞る</span>'+(IK?'<select class="ksel" aria-label="府県">'+[["",RG.n]].concat(PREF.map(function(p){return [p,p]})).map(function(p){return '<option value="'+p[0]+'"'+(S.p===p[0]?' selected':'')+'>'+p[1]+'</option>'}).join("")+'</select>':'')+o.map(function(x){return '<button class="chip'+(S.g===x[0]&&S.w===x[1]?" on":"")+'" data-g="'+x[0]+'" data-w="'+x[1]+'"'+(x[0]?' style="--c:'+G[x[0]][1]+'"':'')+'>'+(x[0]?'<i></i>':'')+x[2]+'</button>'}).join("")+
   (nh?'<button class="chip hvc'+(S.g==="_hv"?" on":"")+'" data-g="_hv" data-w="now">'+HVI+'残した '+nh+'</button>':"")}
function drawChips(){if(KN)return drawKn();if(S.g==="_hv"&&!Object.keys(HV).length){S.g="";saveQ()}var ks=kinds();$("#chips").style.display=ks.length<2&&!Object.keys(HV).length?"none":"";var nh=Object.keys(HV).length;$("#chips").innerHTML='<button class="chip'+(S.g?"":" on")+'" data-g="">すべて</button>'+(nh?'<button class="chip hvc'+(S.g==="_hv"?" on":"")+'" data-g="_hv">'+HVI+'残した '+nh+'</button>':"")+kinds().map(function(k){return '<button class="chip'+(S.g===k?" on":"")+'" data-g="'+k+'" style="--c:'+G[k][1]+'"><i></i>'+G[k][3]+'</button>'}).join("")}
$("#chips").addEventListener("change",function(e){var t=e.target;if(!t.classList.contains("ksel"))return;S.p=t.value;S.n=24;if(typeof setSeg==="function")try{setSeg(S.p)}catch(_){}sync();go(true)});
$("#chips").addEventListener("click",function(e){var b=e.target.closest(".chip");if(!b)return;S.g=b.dataset.g;if(b.dataset.w)S.w=b.dataset.w;S.n=24;sync();go(true)});
function sync(){drawChips();S_.navCur(S.w);saveQ();if(REM)try{if(S.p)localStorage.setItem(PK,S.p);else localStorage.removeItem(PK)}catch(e){}}
var cache={};
/* 12/14 夜の競合UI/UX調べ（Japan Explorers・Walker）：点灯の「いま点灯中／何時から／きょうは終了」を一覧で分ける → 時間（h）がある催しのカードに出す */
function tenko(x){var m=/^(\d{1,2}):(\d{2})\s*[-〜~]\s*(\d{1,2}):(\d{2})/.exec(x.h||"");if(!m||!x.s||!x.e||x.sh||(x.k!=="light"&&x.k!=="xmas"))return "";/* 12/14 10:10 夜の UI/UX：謎解き（開館時間）に「いま点灯中」が出ていた → 光・イルミとクリスマスだけ */var n=new Date(Date.now()+324e5),d=n.toISOString().slice(0,10),t=n.getUTCHours()*60+n.getUTCMinutes();if(d<x.s||d>x.e)return "";if(x.nd&&x.nd.indexOf(d)>=0)return '<b class="lit off">きょうは点灯なし</b>';var a=+m[1]*60+(+m[2]),b=+m[3]*60+(+m[4]),bh=(+m[3]>=24?(+m[3]-24):+m[3])+":"+m[4];
/* 12/23 昼から開く催し（てんしばのマーケット 11:00〜）に「11:00から点灯」と出ていた → 15時より前に始まる物は「点灯」と言わない */if(+m[1]<15&&+m[1]>4)return t>=a&&t<b?'<b class="lit on">いま開いています・'+bh+'まで</b>':t<a?'<b class="lit">'+(+m[1])+":"+m[2]+'から</b>':'<b class="lit off">きょうは終わりました</b>';
 if(t>=a&&t<b||t+1440<b)return '<b class="lit on">'+(document.documentElement.classList.contains("k6")?"点灯中〜"+bh:"いま点灯中・"+bh+"まで")+'</b>';if(t<a)return '<b class="lit">'+(+m[1])+":"+m[2]+'から点灯</b>';return '<b class="lit off">きょうの点灯は終了</b>'}
/* 12/20 手本O①：料金の札。「無料」は緑、入場料などがはっきり読める時だけ「1,200円」（分からない物は出さない） */
function yen(x){if(x.yen!=null)return x.yen;if(x.f)return "無料";var t=[x.fe,x.v,x.a].filter(Boolean).join("。");var m=/(?:^|[。、\s・（(]|一般|大人|入場料|入館料|観覧料|参加費|料金|中学生以上|高校生以上)[:：\s]*([1-9]\d{0,2}(?:,\d{3})+|[1-9]\d{2,4})円/.exec(t);if(m&&!/割引|ポイント|送料|駐車/.test(t.slice(Math.max(0,m.index-6),m.index+m[0].length)))return m[1]+"円";if(/(入場|入館|観覧|参加|見学|拝観)無料|^無料/.test(t))return "無料";return ""}
function yenTag(x){var y=yen(x);return y?'<i class="yen'+(y==="無料"?" fr":"")+'">'+y+'</i>':""}
/* 1/2 同じ写真（ひらかたパークの観覧車）が上のほうに何枚も並んでいた → 1つの一覧では最初の1枚だけ写真、あとは印の絵 */function una(L){var U={};return L.map(function(x){if(!x.im)return x;if(!U[x.im]){U[x.im]=1;return x}var y=x._u1||(x._u1=Object.assign({},x));y.im="";y.nx=1;return y})}
function card(x){var ck=x.i+(x.nx===1?"n":"");if(cache[ck])return cache[ck];
  var a=el('<a class="cd" href="'+(x.o?"/o/"+x.o:esc(x.u))+'" data-i="'+x.i+'" style="--gc:'+x.g[1]+'"><div class="im" style="background-color:'+(x.th?avg(x.th):x.g[2])+'">'+(x.im?'<img alt="" loading="lazy" decoding="async" onerror="this.onerror=null;this.src=this.src.replace(\'/ph/m/\',\'/ph/\')" src="'+sm(x)+'">':tile(x))+(document.documentElement.classList.contains("k6")?lt(x)+yenTag(x):"")+'</div>'+
   '<span class="hv'+(HV[hvKey(x)]?" on":"")+'" role="button" tabindex="0" aria-label="♡で残す" aria-pressed="'+(HV[hvKey(x)]?"true":"false")+'">'+HVI+'</span><div class="lb"><span class="g">'+x.g[3]+'</span><span>'+esc(x.p)+(city(x)?'・'+esc(city(x)):'')+'</span>'+(document.documentElement.classList.contains("k6")?"":lt(x))+'</div><h4>'+KTW(esc(x.t)).replace(/(^|[^\d.,])(\d[\d.,]*\d)/g,'$1<span class="nw">$2</span>')+'</h4>'+(x.hk?'<p class="hk">'+esc(x.hk)+'</p>':'')+'<div class="dt">'+tenko(x)+(x.sh?'<b class="shd">'+(x.sh==="休みの日"?"きょうはお休み":"きょうは休館")+'</b>':'')+when(x)+(hm(x)&&!tenko(x)?'<span class="tm">'+hm(x)+'</span>':'')+'</div><div class="vn">'+esc(S_.basho(vnOf(x),x.p))+'</div></a>');
  var im=$("img",a);if(im){if(im.complete)im.classList.add("ld");else im.onload=function(){im.classList.add("ld")}}
  return cache[ck]=a}
var grid=$("#grid"),first=true;
function hvTap(e){var h=e.target.closest&&e.target.closest(".hv");if(!h)return;e.preventDefault();e.stopPropagation();
  var c=h.closest(".cd"),x=IT.filter(function(y){return String(y.i)===c.dataset.i})[0];if(!x)return;var k=hvKey(x);
  if(HV[k])delete HV[k];else{HV[k]=1;try{navigator.sendBeacon("/c",JSON.stringify({k:"♡："+x.t.slice(0,60)}))}catch(er){}}
  hvSave();h.classList.toggle("on",!!HV[k]);h.setAttribute("aria-pressed",HV[k]?"true":"false");
  if(!RM)h.animate([{transform:"scale(1)"},{transform:"scale(1.35)"},{transform:"scale(1)"}],{duration:360,easing:"cubic-bezier(.3,1.6,.5,1)"});
  var was=S.g;drawChips();if(was==="_hv")go(true)}
grid.addEventListener("click",hvTap,true);grid.addEventListener("keydown",function(e){if((e.key==="Enter"||e.key===" ")&&e.target.classList&&e.target.classList.contains("hv"))hvTap(e)},true);
function go(anim){var L=pick(),show=L.slice(0,S.n),pr=S.p||RG.n,wl={now:"開催中",we:"今週末",up:"これから",end:"7日以内に終わる",td:"きょうまで",new:"7日以内に始まる"}[S.w];
  if(M2){var wc=wCounts();$("#wt").innerHTML=[["now","開催中"],["we","今週末"],["end","まもなく終了"],["up","これから"]].map(function(w){return '<button role="tab" data-w="'+w[0]+'" aria-selected="'+(S.w===w[0])+'"'+(S.w===w[0]?' class="on"':'')+'>'+w[1]+'<small>'+wc[w[0]]+'</small></button>'}).join("");
    $("#ch").innerHTML=esc(pr)+(S.g==="_hv"?"・♡で残した":S.g&&G[S.g]?"・"+G[S.g][3]:"")+(S.w==="td"||S.w==="new"?"・"+wl:"")+" <b data-n='"+L.length+"'>"+L.length+"</b>件"+(S.w==="we"?'<small>'+(SAT===SUN?md(SUN):md(SAT)+"・"+md(SUN))+'</small>':"")}
  else{$("#ch").innerHTML=esc(pr)+"・"+(S.g==="_hv"?"♡で残した":wl)+" <b data-n='"+L.length+"'>"+L.length+"</b>件";$("#cs").textContent=S.g==="_hv"?"この端末にだけ残っています":S.g&&G[S.g]?G[S.g][3]:(S.w==="we"?(SAT===SUN?md(SUN):md(SAT)+"・"+md(SUN)):"")}
  if(anim&&!first)S_.countUp($("#ch b"));
  var old={};if(anim&&!RM)$$(".cd",grid).forEach(function(c){old[c.dataset.i]=c.getBoundingClientRect()});
  var frag=document.createDocumentFragment();una(show).forEach(function(x){frag.appendChild(card(x))});grid.replaceChildren(frag);
  if(!L.length)grid.innerHTML='<div class="none" style="grid-column:1/-1">この条件のおでかけは、いまはありません</div>';
  /* 1/1 季節が終わって1件も無いページ（紅葉・クリスマスケーキ）が「この条件の…ありません」だけで行き止まりだった → 終わった事と次に見る所を言う */
  var KO={koyo:["この秋の紅葉は終わりました。つぎの秋にまた更新します。",[["おでかけを見る","/odekake"],["イルミネーションを見る","/illumination"]]],cake:["クリスマスケーキの予約は終わりました。つぎの秋にまた更新します。",[["バレンタインの催しを見る","/valentine"],["いちご狩りを見る","/ichigo"]]],toshikoshi:["除夜の鐘と年越しの催しは終わりました。つぎの冬にまた更新します。",[["初詣を見る","/hatsumode"],["おでかけを見る","/odekake"]]],christmas:["クリスマスの催しは終わりました。つぎの冬にまた更新します。",[["イルミネーションを見る","/illumination"],["おでかけを見る","/odekake"]]]}[location.pathname.split("/")[1].split("-")[0].replace(/\.html$/,"")];
  if(!L.length&&KO&&!IT.some(NP))grid.innerHTML='<div class="none" style="grid-column:1/-1">'+KO[0]+KO[1].map(function(a){return '<a class="dlk" href="'+a[1]+'" style="display:block;margin-top:14px;text-decoration:underline;text-underline-offset:4px">'+a[0]+'</a>'}).join("")+'</div>';
  $("#mr").innerHTML=L.length>S.n?'<button class="more">もっと見る（'+S.n+' / '+L.length+'件を表示中）</button>':"";
  if(anim&&!RM)$$(".cd",grid).forEach(function(c,k){var o=old[c.dataset.i],n=c.getBoundingClientRect();
    if(o){var dx=o.left-n.left,dy=o.top-n.top;if(dx||dy)c.animate([{transform:"translate("+dx+"px,"+dy+"px)"},{transform:"none"}],{duration:480,easing:"cubic-bezier(.2,.9,.25,1)"})}
    else if(n.top<innerHeight+40)c.animate([{opacity:0,transform:"translateY(14px) scale(.98)"},{opacity:1,transform:"none"}],{duration:420,delay:Math.min(k,8)*35,easing:"cubic-bezier(.2,.9,.25,1)",fill:"backwards"})});
  if(anim){var top=$("#sent").getBoundingClientRect().top+scrollY;if(scrollY>top)scrollTo({top:top,behavior:"smooth"})}
  first=false}
$("#mr").addEventListener("click",function(e){if(e.target.closest(".more")){S.n+=24;go(false)}});
sync();go(false);
/* 12/20 owner「やって」（戻った時の位置）：1件のページへ行って戻ると「もっと見る」の分が消えて一番上に戻っていた → 件数とスクロールを覚えて戻す（同じ絞り込みの時だけ） */(function(){var BK="tn_odk_bk:"+location.pathname;try{var nv=performance.getEntriesByType&&performance.getEntriesByType("navigation")[0],b=JSON.parse(sessionStorage.getItem(BK)||"null");if(b&&b.q===location.search&&(!nv||nv.type==="back_forward")){if(b.n>S.n){S.n=b.n;go(false)}if("scrollRestoration" in history)history.scrollRestoration="manual";requestAnimationFrame(function(){scrollTo(0,b.y)})}}catch(e){}
  addEventListener("pagehide",function(){try{sessionStorage.setItem(BK,JSON.stringify({q:location.search,n:S.n,y:scrollY}))}catch(e){}})})();
/* 12/9 印が画面の下にある時（開いた直後など）も「貼り付き」になり、上に戻すと一覧が跳ねていた → 印が上へ抜けた時だけ */new IntersectionObserver(function(e){$("#bar").classList.toggle("stuck",!e[0].isIntersecting&&e[0].boundingClientRect.top<0)}).observe($("#sent"));
function lit(e){var c=e.target.closest&&e.target.closest(".cd");if(!c)return;var r=$(".im",c).getBoundingClientRect();c.style.setProperty("--x",(e.clientX-r.left)+"px");c.style.setProperty("--y",(e.clientY-r.top)+"px");c.classList.add("lit");clearTimeout(c._t);c._t=setTimeout(function(){c.classList.remove("lit")},700)}
grid.addEventListener("pointermove",function(e){if(e.pointerType==="mouse")lit(e)});

/* 1件の板 */
function openItem(x,from){if(!x)return;var tot=Math.max(1,diff(x.s,x.e)),gone=Math.max(0,Math.min(tot,diff(x.s,TD))),pc=x.st==="now"?gone/tot:0,mq=encodeURIComponent((x.v||"")+" "+(x.a||x.p));
  S_.sheet('<div class="pim" style="background-color:'+(x.th?avg(x.th):x.g[2])+'">'+(x.im?'<img src="'+img(x)+'" alt="">':tile(x))+'</div><div class="bd" style="--gc:'+x.g[1]+'">'+
   '<div class="lb"><span class="g">'+x.g[3]+'</span><span>'+esc(x.p)+'・'+esc(x.a)+'</span></div><h2>'+KTW(esc(x.t))+'</h2>'+(x.o?'<a class="hdl" href="/o/'+x.o+'" style="display:inline-block;margin:-2px 0 8px;font-size:13px;font-weight:600;color:var(--gc);text-decoration:underline;text-underline-offset:3px">くわしいページを開く ›</a>':"")+(x.hk?'<p class="hk">'+esc(x.hk)+'</p>':"")+
   '<div class="per"><div class="row"><span>'+md(x.s)+'</span><span>'+md(x.e)+'</span></div><div class="tr"><i data-w="'+pc.toFixed(3)+'" style="background:'+x.g[1]+'"></i>'+(x.st==="now"?'<b style="left:'+(pc*100)+'%;border-color:'+x.g[1]+'"></b>':"")+'</div>'+
   '<div class="big">'+(x.sh==="休みの日"&&nx(x)?"きょうはお休み・次は "+(diff(TD,nx(x))===1?"あした ":"")+md(nx(x))+"（"+wdj(nx(x))+"）":x.sh?(x.sh==="休みの日"?"きょうはお休み":"きょうは"+x.sh)+"・終わりまで あと"+x.left+"日":x.pk?(x.st==="up"?"見頃の時期まで あと"+diff(TD,x.s)+"日":"いまが見頃の時期です"):x.st==="up"?"あと"+diff(TD,x.s)+"日で始まります":x.left===0?"きょうまで":"終わりまで あと"+x.left+"日")+'</div></div>'+
   '<dl class="kv">'+(x.v?'<dt>会場</dt><dd>'+esc(x.v)+'</dd>':"")+'<dt>場所</dt><dd>'+esc(x.a||x.p)+'</dd>'+(x.h?'<dt>時間</dt><dd>'+esc(x.h)+'</dd>':"")+(x.fe?'<dt>料金</dt><dd>'+esc(x.fe)+'</dd>':x.f?'<dt>料金</dt><dd>無料</dd>':"")+(x.pk?'<dt>見頃</dt><dd>'+esc(x.pk)+'</dd>':"")+'</dl>'+
   (x.ds?'<p class="ds">'+esc(x.ds)+'</p>':"")+
   '<div class="acts"><a class="pr" href="'+esc(x.u)+'" target="_blank" rel="noopener">公式サイトで確かめる</a><a href="https://www.google.com/maps/search/?api=1&query='+mq+'" target="_blank" rel="noopener">地図で開く</a>'+(x.o?'<a href="/o/'+x.o+'">くわしいページ</a>':'<button data-share="1">送る</button>')+'</div>'+
   (x.cr?'<p class="cr">写真：'+(x.cu?'<a href="'+esc(x.cu)+'" target="_blank" rel="noopener">'+esc(x.cr)+'</a>':esc(x.cr))+'</p>':"")+'</div>',from)}
grid.addEventListener("click",function(e){var a=e.target.closest(".cd");if(!a||e.metaKey||e.ctrlKey)return;e.preventDefault();openItem(BYI[a.dataset.i],$(".im",a))});

/* ---- 地図（府県の色の地図はそのまま・まわりを作り直し）。いまの絞り込みと同じ物が出る ---- */
var PC=RG.pc,FL=RG.fl;
var LB=RG.lb;
var mp=null,vb={x:10,y:15,w:200,h:250},mpL=[],mpSel=-1,moved=false;
function mapOpen(){if(!mp){mp=el('<div class="mp" id="mp"><div class="mph"><b>'+RG.n+'おでかけマップ</b><small id="mpn"></small><button class="mpx" aria-label="閉じる">×</button></div>'+
  '<svg id="mps" viewBox="'+RG.vb+'" preserveAspectRatio="xMidYMid meet"><g id="mpg"><g class="nb">'+D.map.nb.map(function(d){return '<path d="'+d+'"/>'}).join("")+'</g>'+
  Object.keys(D.map.pref).map(function(p){return '<path class="pf" data-p="'+p+'" d="'+D.map.pref[p]+'" style="--f:'+FL[p]+';--c:'+PC[p]+'"/>'}).join("")+
  Object.keys(LB).map(function(p){return '<text class="pl" x="'+LB[p][0]+'" y="'+LB[p][1]+'" style="fill:'+PC[p]+'">'+p+'</text>'}).join("")+'<g id="mpp"></g></g></svg>'+
  '<div class="mpz"><button data-z="1.6">＋</button><button data-z="0.625">－</button><button data-z="0">全体</button></div><div class="mpc" id="mpc"></div></div>');document.getElementById("app").appendChild(mp);
  $(".mpx",mp).onclick=function(){mapClose()};mapGest();
  $(".mpz",mp).addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;var z=+b.dataset.z;if(!z)fit(10,15,200,250);else zoom(z,vb.x+vb.w/2,vb.y+vb.h/2,true)});
  $("#mps").addEventListener("click",function(e){if(moved)return;var c=e.target.closest(".pin");if(c){selPin(+c.dataset.k,true);return}var f=e.target.closest(".pf");if(f){var bb=f.getBBox();fit(bb.x-6,bb.y-6,bb.width+12,bb.height+12)}});
  $("#mpc").addEventListener("scroll",function(){clearTimeout(mp._t);mp._t=setTimeout(function(){var c=$("#mpc"),w=c.firstChild?c.firstChild.offsetWidth+10:1,k=Math.round(c.scrollLeft/w);if(k!==mpSel)selPin(k,false)},90)},{passive:true});
  $("#mpc").addEventListener("click",function(e){var a=e.target.closest(".mcd");if(a){e.preventDefault();openItem(BYI[a.dataset.i])}})}
  history.pushState({mp:1},"");mp.classList.add("op");document.body.style.overflow="hidden";drawPins();
  if(S.p){var f=$('.pf[data-p="'+S.p+'"]',mp),bb=f.getBBox();fit(bb.x-6,bb.y-6,bb.width+12,bb.height+12,true)}else fit(10,15,200,250,true)}
function mapClose(back){if(!mp||!mp.classList.contains("op"))return;mp.classList.remove("op");document.body.style.overflow="";if(back!==false&&history.state&&history.state.mp)history.back();S_.navCur(S.w)}
addEventListener("popstate",function(){if(mp&&mp.classList.contains("op")&&!(history.state&&(history.state.mp||history.state.sh)))mapClose(false)});
function drawPins(){mpL=pick().filter(function(x){return x.xy});$("#mpn").textContent=(S.p||RG.n)+"・"+{now:"開催中",we:"今週末",up:"これから",end:"まもなく終わる",td:"きょうまで",new:"もうすぐ始まる"}[S.w]+" "+mpL.length+"か所";
  $$(".pf",mp).forEach(function(f){f.classList.toggle("dim",!!S.p&&f.dataset.p!==S.p)});
  $("#mpp").innerHTML=mpL.map(function(x,k){return '<g class="pin" data-k="'+k+'" transform="translate('+x.xy[0]+' '+x.xy[1]+')"><g class="pi" style="animation-delay:'+Math.min(k,40)*18+'ms"><circle class="ring" r="4.2" style="stroke:'+x.g[1]+'"/><circle class="dt2" r="2.1" style="fill:'+x.g[1]+'"/></g></g>'}).join("");
  $("#mpc").innerHTML=mpL.map(function(x){return '<a class="mcd" href="#" data-i="'+x.i+'" style="--gc:'+x.g[1]+'"><span class="mim" style="background-color:'+(x.th?avg(x.th):x.g[2])+'">'+(x.im?'<img src="'+sm(x)+'" onerror="this.onerror=null;this.src=this.src.replace(\'/ph/m/\',\'/ph/\')" alt="" loading="lazy">':tile(x))+'</span><span class="mtx"><span class="lb"><span class="g">'+x.g[3]+'</span><span>'+esc(x.p)+'</span>'+lt(x)+'</span><b>'+KTW(esc(x.t))+'</b><small>'+when(x)+'・'+esc(S_.basho(x.v||x.a,x.p))+'</small></span></a>'}).join("");
  mpSel=-1;if(mpL.length)selPin(0,false,true);pinScale()}
function selPin(k,fromPin,quiet){mpSel=k;$$(".pin",mp).forEach(function(p){p.classList.toggle("on",+p.dataset.k===k)});var on=$('.pin[data-k="'+k+'"]',mp);if(on)on.parentNode.appendChild(on);
  if(fromPin){var c=$("#mpc"),a=c.children[k];if(a)c.scrollTo({left:a.offsetLeft-(c.clientWidth-a.offsetWidth)/2,behavior:"smooth"})}
  var x=mpL[k];if(!quiet&&x){var cx=x.xy[0],cy=x.xy[1];if(cx<vb.x+vb.w*.15||cx>vb.x+vb.w*.85||cy<vb.y+vb.h*.15||cy>vb.y+vb.h*.7)fit(cx-vb.w/2,cy-vb.h*.42,vb.w,vb.h)}}
function setVB(){$("#mps").setAttribute("viewBox",vb.x+" "+vb.y+" "+vb.w+" "+vb.h);pinScale()}
function pinScale(){var s=Math.max(.35,Math.min(1.2,vb.w/200));$$(".pi",mp).forEach(function(p){p.setAttribute("transform","scale("+s+")")});$$(".pl",mp).forEach(function(t){t.style.fontSize=(9*s)+"px"})}
function fit(x,y,w,h,inst){var sv=$("#mps"),r=sv.clientWidth/Math.max(1,sv.clientHeight);if(w/h<r){var nw=h*r;x-=(nw-w)/2;w=nw}else{var nh=w/r;y-=(nh-h)/2;h=nh}
  if(inst||RM){vb={x:x,y:y,w:w,h:h};setVB();return}var a={x:vb.x,y:vb.y,w:vb.w,h:vb.h},t0=performance.now();
  (function f(t){var k=Math.min(1,(t-t0)/520),e=1-Math.pow(1-k,3);vb={x:a.x+(x-a.x)*e,y:a.y+(y-a.y)*e,w:a.w+(w-a.w)*e,h:a.h+(h-a.h)*e};setVB();if(k<1)requestAnimationFrame(f)})(t0)}
function zoom(z,cx,cy,anim){var w=Math.max(18,Math.min(260,vb.w/z)),h=vb.h*w/vb.w;var x=cx-(cx-vb.x)*w/vb.w,y=cy-(cy-vb.y)*h/vb.h;if(anim)fit(x,y,w,h);else{vb={x:x,y:y,w:w,h:h};setVB()}}
function mapGest(){var sv=$("#mps"),pts={},st=null;
  function scl(){var r=sv.getBoundingClientRect();return Math.max(vb.w/r.width,vb.h/r.height)}
  function toSvg(cx,cy){var r=sv.getBoundingClientRect(),s=scl(),ox=(r.width*s-vb.w)/2,oy=(r.height*s-vb.h)/2;return [vb.x-ox+(cx-r.left)*s,vb.y-oy+(cy-r.top)*s]}
  function snap(){st={vb:{x:vb.x,y:vb.y,w:vb.w,h:vb.h},pts:JSON.parse(JSON.stringify(pts))}}
  sv.addEventListener("pointerdown",function(e){pts[e.pointerId]=[e.clientX,e.clientY];if(Object.keys(pts).length===1)moved=false;snap()});
  sv.addEventListener("pointermove",function(e){if(!pts[e.pointerId]||!st)return;pts[e.pointerId]=[e.clientX,e.clientY];var ids=Object.keys(pts);
    if(ids.length===1){var p0=st.pts[ids[0]];if(!p0)return;var dx=e.clientX-p0[0],dy=e.clientY-p0[1];if(Math.abs(dx)+Math.abs(dy)>6)moved=true;if(!moved)return;var s=scl();vb={x:st.vb.x-dx*s,y:st.vb.y-dy*s,w:st.vb.w,h:st.vb.h};setVB()}
    else{var a0=st.pts[ids[0]],b0=st.pts[ids[1]],a1=pts[ids[0]],b1=pts[ids[1]];if(!a0||!b0)return;moved=true;var d0=Math.hypot(a0[0]-b0[0],a0[1]-b0[1]),d1=Math.hypot(a1[0]-b1[0],a1[1]-b1[1]);
      vb={x:st.vb.x,y:st.vb.y,w:st.vb.w,h:st.vb.h};var c=toSvg((a0[0]+b0[0])/2,(a0[1]+b0[1])/2);zoom(d1/Math.max(1,d0),c[0],c[1],false)}});
  function up(e){delete pts[e.pointerId];snap()}
  sv.addEventListener("pointerup",up);sv.addEventListener("pointercancel",up);sv.addEventListener("pointerleave",up);
  sv.addEventListener("wheel",function(e){e.preventDefault();var c=toSvg(e.clientX,e.clientY);zoom(e.deltaY<0?1.15:1/1.15,c[0],c[1],false)},{passive:false})}

/* 見本：新しい地図（map2.js を開く時だけ読む） */
var O=S_.od={S:S,saveQ:saveQ,byi:BYI,openItem:openItem,pick:pick,counts:wCounts,img:img,avg:avg,tile:tile,lt:lt,when:when,icon:function(k){return D.icons[k]||D.icons.spot||""},gname:function(k){return k==="_hv"?"♡で残した物":G[k]?G[k][3]:""},
  changed:function(){S.n=24;setSeg(S.p);sync();go(false)}};
function map2(){if(O.mapOpen){O.mapOpen();return}var s=document.createElement("script");s.src="/shin/map2.js?v=1121a";s.onload=function(){O.mapOpen()};document.head.appendChild(s)}
if(M2)$("#wt").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;S.w=b.dataset.w;S.n=24;sync();go(true)});
if(M2)$("#tomap").onclick=map2;
S_.onNav(function(a){if(a==="map"){S_.navCur("map");if(M2)map2();else mapOpen();return}if(M2&&O.mapClose)O.mapClose();else mapClose();S.w=a;S.n=24;sync();go(true);var top=$("#sent").getBoundingClientRect().top+scrollY;scrollTo({top:top,behavior:"smooth"})});
S_.navCur(S.w);S_.ready();
})();
