/* 1/2 長い片仮名の題が「スタンプラリ／ー」「イルミネー／ション」と途中で折れていた → 言葉の切れ目（イルミネーション・スタンプラリーなどの前）に折れてよい印を入れる */
window.KTW=window.KTW||function(h){return String(h).replace(/([゠-ヿ一-龥々])(?=(?:イルミネーション|スタンプラリー|ナイトラリー|イルミナージュ|スカイツリー|フェスティバル|フェスタ|ライトアップ|コレクション|ミュージアム|マーケット|ガーデンプレイス|ガーデン|コンサート|クリスマス|バレンタイン|ショコラ|チョコレート|プロジェクト|ワールド|センター|スケート|パーク|ホール|ワークショップ|ショップ|キャンペーン|アトラクション|ステーション|プラネタリウム|オーケストラ|アイスリンク|プレイス|ミッドタウン|カーニバル|フェア|バザール|キャンドル|シアター|サーカス|アリーナ|タワー|マラソン|ウォーク|ハイキング|セレクション|ギャラリー|カフェ|スタジオ|レストラン|ストア|マルシェ)(?![゠-ヿ]))/g,"$1\u200b").replace(/([゠-ヿ]{3})(?=[一-龥]{2})/g,"$1\u200b").replace(/スカイツリータウン/g,"\u200bスカイツリー\u200bタウン").replace(/ららぽーと/g,'\u200b<span class="nw">ららぽーと</span>\u200b').replace(/ナンバーワン/g,'\u200b<span class="nw">ナンバーワン</span>')};
/* 新しいHP：一覧の形（初詣・開店閉店・泊まり・いまから行ける・ランキング）。
   役目＝そのページの物が一目で並び、府県と種類で絞れて、押すと板で中身が全部分かる。
   こだわり＝おでかけと同じ写真の2列カード（写真の無い物は細い線の行）・いまから行けるは「いる場所から何分」で並ぶ。 */
(function(){
"use strict";
var HS0=location.hash;   /* saveQ が URL を書き直すと # が消えるので、先に取っておく */
/* 11/22 見本 ?sd=1（会議の今週の重点）：まちランキングの1本を読んだ後に、相談の入口を1つ */
/* 11/22 owner「おけ」：長い順位表は10位まで見せて、11位から下はたたむ（相談の札が早く目に入るように） */
/* 12/31 灰色の箱に文字で並んでいた順位を、番号・名前・棒・数の行に（形は rkx と同じ）。駅の行には「近くの土地」の値段をすぐ下に。3行以上つづく「〇位 名前 数」だけ。読めない行は今までどおり文字で出す */
function rkBody(t,ek){var e=esc,RL=/^[\s　・■]*(\d+)位[\s　]+(.+?)[\s　：]*([+＋\-−±]?\d[\d,.]*(?:万[\d,]*)?(?:千[\d,]*)?)(%|％|ポイント|万円\/㎡|円\/㎡|万円|円|人|棟|件|戸)((?:（[^）]*）)?)$/,G=[],LK={};
  (ek||[]).forEach(function(l){var m=/1㎡ ([\d.,]+万円)/.exec(l[2]||"");if(m)LK[l[0].replace(/駅の近く$/,"")]=[l[1],m[1],l[0]]});
  t.split("\n").forEach(function(l){var m=RL.exec(l),q=G[G.length-1];if(m&&q&&q.r&&+m[1]<+q.r[q.r.length-1][1])q=null;if(!q||!q.r!==!m)G.push(q=m?{r:[],s:[]}:{s:[]});q.s.push(l);if(m)q.r.push(m)});
  var num=function(m){var a=/^([+＋\-−±]?)([\d,.]*?)(?:万([\d,]*))?(?:千([\d,]*))?$/.exec(m[3]);if(!a)return NaN;var f=function(x){return x?parseFloat(x.replace(/,/g,"")):0},v;
      if(m[3].indexOf("万")>=0)v=f(a[2])*1e4+(m[3].indexOf("千")>=0?f(a[3])*1e3+f(a[4]):f(a[3]));else v=m[3].indexOf("千")>=0?f(a[2])*1e3+f(a[4]):f(a[2]);return /[\-−]/.test(a[1])?-v:v},
   li=function(m,mx){var n=m[2],k=LK[n],v=num(m);return '<li><span class="n">'+m[1]+'</span><div><b>'+e(n)+'</b>'+(m[5]?'<small>'+e(m[5])+'</small>':"")+(k?'<a class="ck" href="'+e(k[0])+'" data-k="駅の近くの土地｜'+e(k[2])+'">近くの土地 1㎡ '+e(k[1])+' ›</a>':"")+'</div><span class="v">'+e(m[3])+'<small>'+e(m[4])+'</small></span>'+(mx?'<i class="b" style="--w:'+Math.max(2,v/mx*100).toFixed(1)+'%"></i>':"")+'</li>'};
  return G.map(function(g){if(!g.r||g.r.length<3){var x=g.s.join("\n").replace(/^\n+|\n+$/g,"");return x?'<div class="tx">'+e(x)+'</div>':""}
    var V=g.r.map(num),ok=V.every(function(v){return v>=0})&&g.r.every(function(m){return m[4]===g.r[0][4]}),mx=ok?Math.max.apply(null,V):0,a=[],h=[];
    g.r.forEach(function(m){(+m[1]>10?h:a).push(li(m,mx))});if(h.length<4){a=a.concat(h);h=[]}
    return (a.length?'<ol class="rkl">'+a.join("")+'</ol>':"")+(h.length?'<details class="rkm"><summary>11位から下を見る（'+h.length+'件）</summary><ol class="rkl">'+h.join("")+'</ol></details>':"")}).join("")}
var SD=1;try{var _sd=location.search.match(/[?&]sd=([01])/);if(_sd)localStorage.setItem("tn_sd2",_sd[1]);SD=localStorage.getItem("tn_sd2")!=="0"}catch(e){}
var S_=window.SHIN,$=S_.$,$$=S_.$$,el=S_.el,esc=S_.esc,TD=S_.TD,diff=S_.diff,md=S_.md,dd=S_.dd,RM=S_.RM,D=S_.data;
var RG=S_.reg,PREF=RG.pref,PG=D.page||{},K=PG.K||{},VIEW=PG.view||"grid";
/* 12/11 一覧の行で「いつ・何時」（hk）が消えていた（初売り・年越し・クリスマス・ごみ・ケーキ）→ 全部の行に hk がある一覧は出す */if(D.items.length&&D.items.every(function(x){return x.hk}))document.documentElement.classList.add("hkall");
if(D.items.some(function(x){return x.bgs}))document.head.insertAdjacentHTML("beforeend","<style>.lt.hc{display:inline-flex;align-items:center;gap:4px;border:0}.lt.hc:before{content:'';width:5px;height:5px;border-radius:50%;background:currentColor;opacity:.75}.lt.hc.yo{background:#EEF0FF;color:#3B3FB6}.lt.hc.pk{background:#EAF7EF;color:#1D7A46}.lt.hc.np{background:#FDEEEE;color:#B42318}.lt.hc.kk{background:#FFF4E5;color:#9A5B00}.lt.hc.dn{background:#EAF4FB;color:#1B5E8C}</style>");var IT=D.items.filter(function(x){return !x.e||x.e>=TD}).map(function(x,i){x.i=i;x.st=x.s?(x.s<=TD?"now":"up"):"";x.left=x.e?diff(TD,x.e):null;x.g=K[x.k]||["",PG.c||"#6E6E73"];return x});
var BYI={};IT.forEach(function(x){BYI[x.i]=x});
/* 12/2 owner「開店閉店まえとかわってない」：開店閉店は「2週間の日にちの帯」「話題の初出店」「日ごとの束」の形。日が過ぎた「これから」は「開いた」へ */
var KT=PG.id==="kaiten",KT0=Date.parse(TD+"T00:00:00Z"),KWD="日月火水木金土";
if(KT){IT.forEach(function(x){var s=(x.dd||x.id||"").slice(0,8);x._t=/^\d{8}$/.test(s)?Date.UTC(+s.slice(0,4),+s.slice(4,6)-1,+s.slice(6,8)):KT0;x._n=Math.round((x._t-KT0)/864e5);x._fz=/日は未発表/.test(x.d||"")?1:0;if(x.w==="soon"&&!x._fz&&x._n<0)x.w="done";
    /* 板の大きな字は作った日の数で古くなる→開いた日に数え直す */var lb=((x.d||"").match(/(開店|期間限定|閉店)$/)||[])[1]||"",n=x._n;if(!x._fz)x.big=lb==="閉店"?(n>0?"あと"+n+"日で閉店":n===0?"きょう閉店":"閉店しました"):lb==="期間限定"?(n>0?"あと"+n+"日で始まる（期間限定）":n===0?"きょうから（期間限定）":"開催中（期間限定）"):(n>0?"あと"+n+"日で開店":n===0?"きょう開店":(-n)+"日前に開店")});
  if(PG.tabs)PG.tabs.forEach(function(t){t[1]=t[1].replace(/\s\d+$/,"")+" "+IT.filter(function(x){return x.w===t[0]}).length})}
/* 12/4 owner「開店閉店もお洒落に・なんだこれ」：同じ日・同じ店が2つの発表（公式とプレスリリース）から2回出ていた（関西16件）→ 名前の「店」・空白・全角半角をそろえて1つに（写真がある方を残す） */
if(KT){(function(){var seen={},out=[];function nm(t){t=String(t||"");try{t=t.normalize("NFKC")}catch(e){}return t.replace(/[\s・]/g,"").replace(/店$/,"").toLowerCase()}
  IT.forEach(function(x){var k=(x.dd||x.id||"").slice(0,8)+"|"+x.w+"|"+nm(x.t),o=seen[k];if(!o){seen[k]=x;out.push(x);return}if(!o.im&&x.im){o.im=x.im;o.cr=x.cr;o.cu=x.cu;o.th=x.th}if((x.hk||"").length>(o.hk||"").length&&!/^同じ日に/.test(x.hk||""))o.hk=x.hk});
  if(out.length<IT.length){IT=out;BYI={};IT.forEach(function(x){BYI[x.i]=x});if(PG.tabs)PG.tabs.forEach(function(t){t[1]=t[1].replace(/\s\d+$/,"")+" "+IT.filter(function(x){return x.w===t[0]}).length})}})()}
/* 12/4 新しい形（?nx=1）：頭文字の四角をやめ、写真が無いお店は種類の絵。同じ日に同じチェーンが何店も開く時は1行にまとめる（押すと全部） */
var NX=KT&&(function(pg){var on=false;try{var m=location.search.match(/[?&]nx=([01])/);if(m)localStorage.setItem("tn_nx",m[1]);on=localStorage.getItem("tn_nx")!=="0"}catch(e){on=!/[?&]nx=0/.test(location.search)}
  if(on){var H=document.documentElement;H.classList.add("nx","nx-"+pg);if(!document.getElementById("nxcss")){var l=document.createElement("link");l.id="nxcss";l.rel="stylesheet";l.href="/shin/nx.css?v=18";document.head.appendChild(l)}}return on})("kt");
var KIC={"ごはん":'<path d="M4 12h16a8 8 0 0 1-16 0z"/><path d="M14.5 3.5l-3 7M19 4.5l-5.5 6"/>',"カフェ":'<path d="M5 9.5h11v4.5a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5z"/><path d="M16 10.5h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M8.5 3.5c0 1.6 1.5 1.6 1.5 3.2M12 3.5c0 1.6 1.5 1.6 1.5 3.2"/>',
 "パン・スイーツ":'<path d="M6 12.5h12l-1.6 7.5H7.6z"/><path d="M5 12.5a7 5.5 0 0 1 14 0"/><path d="M12 4.5v2.5"/>',"スーパー・コンビニ":'<path d="M3.5 9.5h17l-1.8 10H5.3z"/><path d="M8 9.5l3-5.5M16 9.5l-3-5.5"/><path d="M9 13v3.5M12 13v3.5M15 13v3.5"/>',
 "ドラッグ・薬":'<rect x="2.8" y="8.6" width="18.4" height="6.8" rx="3.4" transform="rotate(-35 12 12)"/><path d="M9.4 8.4l5.2 7.2"/>',"服・雑貨":'<path d="M10 5.5a2 2 0 1 1 2 2v1.3L3.6 15.4a1 1 0 0 0 .6 1.8h15.6a1 1 0 0 0 .6-1.8L12 8.8"/>',
 "美容・からだ":'<path d="M10 3C10.6 7.5 11.5 8.4 16 9C11.5 9.6 10.6 10.5 10 15C9.4 10.5 8.5 9.6 4 9C8.5 8.4 9.4 7.5 10 3Z"/><path d="M17.5 13.2c.3 2 .7 2.4 2.5 2.7c-1.8.3-2.2.7-2.5 2.7c-.3-2-.7-2.4-2.5-2.7c1.8-.3 2.2-.7 2.5-2.7Z"/>',
 "遊び・体験":'<path d="M3.5 7h17v3a2 2 0 0 0 0 4v3h-17v-3a2 2 0 0 0 0-4z"/><path d="M14.5 7.5v1.5M14.5 11.2v1.6M14.5 15v1.5"/>',"車・家電":'<path d="M9 3v5M15 3v5"/><path d="M6 8h12v3a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>',
 "施設":'<path d="M3.5 20.5h17"/><path d="M5.5 20.5V7l6.5-3.5L18.5 7v13.5"/><path d="M9 10h1.2M13.8 10H15M9 13.5h1.2M13.8 13.5H15M10.5 20.5v-3.8h3v3.8"/>',"泊まる":'<path d="M3 18.5v-11M3 14.5h18v4M21 14.5v-2a3 3 0 0 0-3-3h-7v5"/><circle cx="7" cy="11.5" r="1.7"/>',
 _:'<path d="M4 9.5L5.5 4.5h13L20 9.5"/><path d="M4 9.5a2.7 2.7 0 0 0 5.3 0a2.7 2.7 0 0 0 5.4 0a2.7 2.7 0 0 0 5.3 0"/><path d="M5.5 11.8v8.7h13v-8.7M10 20.5v-5h4v5"/>'};
function kic(x){return '<svg viewBox="0 0 24 24">'+(KIC[x.k]||KIC._)+'</svg>'}
function kbr(t){var m=String(t||"").match(/^([^\s　（(]{2,14})[\s　]+\S/);return m?m[1]:""}
function kmd(t){var d=new Date(t);return (d.getUTCMonth()+1)+"/"+d.getUTCDate()+"（"+KWD[d.getUTCDay()]+"）"}
function kpl(x){var a=(x.a||"").replace(/^(大阪府|京都府|兵庫県|滋賀県|奈良県|和歌山県|東京都|神奈川県|埼玉県|千葉県|茨城県|栃木県|群馬県|山梨県)/,""),m=a.match(/^(.{1,6}?[市区町村])/);return (x.p||"")+(m&&m[1]!==x.p?"・"+m[1]:"")}
function ksp(x){return x.bg&&/^[^を]{0,5}(初出店|初|1号店)$/.test(x.bg)}
function khd(t){return (t||"").replace(/^[「『（(【\[\s]+/,"").charAt(0)}
/* 12/14 夜のPageSpeed（開店一覧 LCP 7.9秒・最初の主な写真が遅れて読まれていた）→ 最初の3枚は先に読む */var KN=0;/* 12/20 16:35 手本④（owner「完全に直して本番にだせ」）：説明が店名と日付をくり返していた（「日本橋高島屋S.C.南館 2026年12月20日(日)開…」）→ 頭の店名・日付を外し、文の切れ目までの短い1文に（40字まで・「…」で切らない）。B（html.k6）だけ */
var K9=document.documentElement.classList.contains("k6");
/* 12/23 本番を目で見て：「downbeat」だけ文の中から抜いて「…フラッグシップの新宿店が。」・「《》韓国発…」・「…喪服レンタル店を」のように約130店の説明が途中で切れていた → ①店名のすぐ前の「どんな店か」の言葉を先に使う ②文の中ほどの店名は抜かない ③助詞で終わる所では切らない（切れ目が無ければ長いまま、長すぎる時は出さない） */
function k9hk(t,h){var s=String(h||"").replace(/&amp;/g,"&").trim(),sq=function(z){return String(z||"").replace(/[\s　]+/g,"")},nm=sq(t),nb=sq(String(t||"").replace(/[（(].*?[）)]/g,""));
  var DAY=/[（(]?\s*(\d{4}年)?\s*\d{1,2}月\d{1,2}日\s*([（(][日月火水木金土祝・]+[）)])?\s*(に|から|より)?\s*(新規|グランド|リニューアル|移転)?\s*(オープン|OPEN|開店|開業|閉店)?\s*(予定|します|いたします)?\s*[!！]?\s*[）)]?/g;
  var tail=function(z){var o;do{o=z;z=z.replace(/\s*(新規|グランド|リニューアル|移転)?\s*(オープン|OPEN|開店|開業|出店|誕生)(予定|します|いたします|決定)?[!！。]*$/,"").replace(/(となる|として|における|による|である|[のがをにはでへと、・\s　])$/,"")}while(z!==o);return z.trim()};
  var bad=function(z){return !z||z.replace(/[\s　、。!！]/g,"").length<8||/^[はがをにへでとのも、」』）》]/.test(z)||/(お知らせ|本日|さらに|ついに|[てしり])$/.test(z)||(z.match(/[「『（(《]/g)||[]).length!==(z.match(/[」』）)》]/g)||[]).length};
  var same=function(a){a=sq(a);return a.length>1&&(a===nm||nm.indexOf(a)>=0||(nb.length>1&&a.indexOf(nb)>=0))};
  /* ① 「24時間ひらいている無人の喪服レンタル店「喪服ステーション」を…」→「24時間ひらいている無人の喪服レンタル店」 */
  var re=/[「『《【“]([^」』》】”]{1,40})[」』》】”]/g,m;while((m=re.exec(s))){if(!same(m[1]))continue;var pre=s.slice(0,m.index).replace(/^[\s\S]*[。！!？?」』》】][\s　]*/,function(z){return /[。！!？?][\s　]*$/.test(z)||/》[\s　]*$/.test(z)?"":z});
    var cut=pre.replace(/^[\s\S]*[。！!？?][\s　]*/,"").replace(DAY,"");if(/(は|が|も|を|に|にて|で|から|へ|と)[\s　]*$/.test(cut))continue;cut=tail(cut);if(cut.length>48){var q=cut.indexOf("、",cut.length-44);cut=q>0?cut.slice(q+1):""}if(!bad(cut)&&!/に関する|公式アカウント|(する|した|れる|ける|える|ある|できる|う|む|く|ぐ|す)$/.test(cut))return cut}
  /* ② 頭の店名・日付を外して、最初の1文 */
  for(var i=0;i<3;i++){var o=s;s=s.replace(/^[『「《【]([^』」》】]{1,40})[』」》】]\s*(が|は|を|も|の)?\s*/,function(z,a,b){return same(a)?"":z});
    if(sq(s).indexOf(nm)===0){var k=0,j=0;while(j<s.length&&k<nm.length){if(!/[\s　]/.test(s[j]))k++;j++}s=s.slice(j).replace(/^\s*(が|は|を|も|の|、)\s*/,"")}
    s=s.replace(/^[\s　、。,.!！]*[（(]?\s*(\d{4}年)?\s*\d{1,2}月\d{1,2}日\s*([（(][日月火水木金土祝・]+[）)])?\s*(に|から)?\s*(グランド|リニューアル|NEW)?\s*(オープン|OPEN|開店|開業|閉店)?(予定)?\s*[）)]?\s*[。、!！]?\s*/,"");if(s===o)break}
  if(/^(の店舗情報|をもちまして|の営業をもちまして|をコンセプトに|NEW OPEN)/.test(s))return "";
  m=s.match(/^(?:[「『][^」』]*[」』]|[^。！!？?])*[。！!？?]?/);var full=(m?m[0]:s).trim(),end=/[。！!？?]$/.test(full);s=full.replace(DAY,"").trim();
  if(s!==full||!end||/(オープン|開店|開業)[!！。]?$/.test(s))s=/(オープン|OPEN|開店|開業|[がをにはでへと、])[!！。]*$/.test(s)?tail(s.replace(/[!！。]+$/,"")):s;
  if(s.length>64){var c=64;while((c=s.lastIndexOf("、",c-1))>=14&&/[がをにはでのともへりしいてらけせめえれべ]$/.test(s.slice(0,c)));s=c>=14?s.slice(0,c)+"。":""}
  if(/…|\.\.\.$|^(下記|上記|以下)のとおり|^時に愛|^[\d\s年月日（）()月火水木金土日]+$|最新情報|公式サイト|情報サイト|ニュース詳細|商業施設です|に先$|プレオープン決定|のページです|ご愛顧|お知らせ|このたび|公式の発表で開店|をもちまして/.test(s))return "";s=s.replace(/^[~〜★\s]+|[<~〜>\s]+$/g,"");/* 1/2 「ニッカホームが…「塗替えニッカ」を1月」「いちご狩りが1/5」のように、言い終わらない文が出ていた → 出さない */if(!/[。！!？?]$/.test(s)&&/(が|を|は|にて|より)\s*([「『][^」』]{1,24}[」』]|[\d\/年月日（）()日月火水木金土・\s]+)[をに]?[\d\/年月日\s]*$/.test(s))return "";return bad(s)?"":s}
/* 12/20 19時 手本F：一色に近い写真（みつぼしや＝オレンジ一色）は写真なしと同じ日付の札に。写真を小さく描いて色のばらつきを測る（同じサイトの写真だけ） *//* 写真が読めなかった時（みつぼしや＝写真が無くて写真の平均色のオレンジ一色の箱だけ残っていた）も日付の札に */window.k9fail=function(im){var sp=im.parentNode,dt=sp&&sp.getAttribute('data-k9');if(!dt)return;var a=dt.split('|');sp.className+=' k9dt';sp.style.backgroundColor='';sp.innerHTML='<b>'+a[0]+'</b><small>'+a[1]+'</small>'};window.k9mono=function(im){try{var w=16,cv=document.createElement('canvas');cv.width=cv.height=w;var g=cv.getContext('2d');g.drawImage(im,0,0,w,w);var d=g.getImageData(0,0,w,w).data,n=w*w,m=[0,0,0],v=[0,0,0],i,k;for(i=0;i<d.length;i+=4)for(k=0;k<3;k++)m[k]+=d[i+k];for(k=0;k<3;k++)m[k]/=n;for(i=0;i<d.length;i+=4)for(k=0;k<3;k++)v[k]+=(d[i+k]-m[k])*(d[i+k]-m[k]);var sd=Math.sqrt((v[0]+v[1]+v[2])/3/n);if(sd<14){var sp=im.parentNode,dt=sp&&sp.getAttribute('data-k9');if(dt){var a=dt.split('|');sp.className=sp.className.replace(/\bkph\b|\bkth\b/g,function(z){return z})+' k9dt';sp.style.backgroundColor='';sp.innerHTML='<b>'+a[0]+'</b><small>'+a[1]+'</small>'}}}catch(e){}};
function kth(x,c){/* 12/20 16:33 手本③（owner「すぐ直せ」）：写真の無い店がベージュの箱にアイコン・オレンジ一色の四角で作りかけに見えた → B は日付の札を大きく */if(K9&&!x.im&&x._t!=null)return '<span class="'+c+' k9dt"><b>'+(x._fz?"未定":(new Date(x._t).getUTCMonth()+1)+"/"+new Date(x._t).getUTCDate())+'</b><small>'+esc(x.bg==="閉店"?"閉店":x.bg==="期間限定"?"期間限定":"開店")+'</small></span>';if(NX&&!x.im)return '<span class="'+c+' nxkt" style="--gc:'+x.g[1]+'">'+kic(x)+'</span>';return '<span class="'+c+'"'+(K9&&x.im&&x._t!=null?' data-k9="'+(x._fz?"未定":(new Date(x._t).getUTCMonth()+1)+"/"+new Date(x._t).getUTCDate())+'|'+esc(x.bg==="閉店"?"閉店":x.bg==="期間限定"?"期間限定":"開店")+'"':'')+' style="background-color:'+(x.im&&x.th?avg(x.th):x.g[1])+'">'+(x.im?'<img alt=""'+(K9&&x._t!=null?' onload="k9mono(this)"':'')+' loading="'+(KN++<3?'eager" fetchpriority="high':'lazy')+'" decoding="async" onerror="this.onerror=null;if(this.src.indexOf(\'/ph/m/\')>0)this.src=this.src.replace(\'/ph/m/\',\'/ph/\');else if(window.k9fail&&this.parentNode&&this.parentNode.getAttribute(\'data-k9\'))k9fail(this);else this.remove()" src="'+(c==="kph"?px(img(x)):sm(x))+'">':'<b>'+esc(khd(x.t))+'</b>')+'</span>'}
function avg(b){try{var h=Uint8Array.from(atob(b),function(c){return c.charCodeAt(0)}),hd=h[0]|h[1]<<8|h[2]<<16,l=(hd&63)/63,p=((hd>>6)&63)/31.5-1,q=((hd>>12)&63)/31.5-1,bb=l-2/3*p,r=(3*l-bb+q)/2,g=r-q;
  var f=function(v){return Math.round(255*Math.max(0,Math.min(1,v)))};return "rgb("+f(r)+","+f(g)+","+f(bb)+")"}catch(e){return ""}}
function img(x){return x.im.indexOf("/")>=0?x.im:"/assets/ph/"+x.im}
/* 12/2 owner「画像の読み込み遅い・画質は良く」：小さな枠は表示の3倍の細かさの小さい版（/assets/ph/m/ 幅720）、無ければ元の写真 */function sm(x){return x.im.indexOf("/")>=0?px(img(x)):"/assets/ph/m/"+x.im}/* 12/10 owner「画像の読み込み遅い」：PR TIMES の発表の絵（prcdn.freetls.fastly.net/release_image）は幅2000px・約200KBのまま出ていた（表示は幅108〜232）→ PR TIMES の幅の指定で720に */function px(u){return /\/release_image\//.test(u)&&/[?&]width=/.test(u)?u.replace(/width=\d+/,"width=720").replace(/height=\d+/,"height=720"):u}
function tile(x){return '<div class="tile'+(x.k==="light"||x.k==="xmas"?" yoru":"")+'" style="--gc:'+x.g[1]+';--gt:color-mix(in srgb,'+x.g[1]+' 9%,#fff)"><svg viewBox="0 0 24 24">'+(D.icons&&(D.icons[x.k]||D.icons._)||"")+'</svg><b>'+esc(x.g[0]||PG.h1)+'</b></div>'}
var FK="ls_fav_"+(PG.id||location.pathname),FAV={};try{FAV=JSON.parse(localStorage.getItem(FK)||"{}")}catch(e){}
function favSave(){try{localStorage.setItem(FK,JSON.stringify(FAV))}catch(e){}}

/* いまから行ける：出発する所と、そこから何分か（直線距離からの目安） */
var ORG=RG.org||[["梅田",34.7025,135.4959],["なんば",34.6666,135.5011],["京都駅",34.9858,135.7588],["三宮",34.6946,135.1955],["奈良駅",34.6809,135.8197],["大津駅",35.0031,135.8648],["和歌山駅",34.2325,135.1913]];
var Q=new URLSearchParams(location.search),S={p:Q.get("p")||PG.p||"",k:Q.get("k")||"",w:Q.get("w")||(PG.tabs?PG.tabs[0][0]:""),n:24,o:null,m:+(Q.get("m")||(PG.near?60:0))};if(KT){(function(){var d=Q.get("d");if(d==="later")S.d=-1;else if(/^\d{8}$/.test(d||"")){var n=Math.round((Date.UTC(+d.slice(0,4),+d.slice(4,6)-1,+d.slice(6,8))-KT0)/864e5);if(n>=0&&n<14)S.d=n}})()}
try{var so=JSON.parse(localStorage.getItem("ls_org")||"null");if(so&&so.length===3)S.o=so}catch(e){}
/* 12/21 C-3：送った先で出発の所が消えた → ?o=駅 */if(Q.get("o")){var qo=ORG.filter(function(o){return o[0]===Q.get("o")})[0];if(qo)S.o=qo}if(!S.o)S.o=ORG[0];/* 12/21 夜 UIUX C-2：街の札を押しても検索窓に入るだけで一覧は絞れていなかった → ?m=街 で本当に絞る */if(KT){S.c=(Q.get("m")||"").normalize("NFKC");S.m=0}
function km(a,b,c,d){var R=6371,x=(c-a)*Math.PI/180,y=(d-b)*Math.PI/180,h=Math.sin(x/2)*Math.sin(x/2)+Math.cos(a*Math.PI/180)*Math.cos(c*Math.PI/180)*Math.sin(y/2)*Math.sin(y/2);return 2*R*Math.asin(Math.sqrt(h))}
function mins(k){return Math.round((k*1.3/38*60+12)/5)*5}
function LATE(x){var n=new Date(Date.now()+9*36e5),t=n.getUTCHours()*60+n.getUTCMinutes();if(t<360||t>=1260)return false;var q=/^(\d{1,2}):(\d\d)$/.exec(x.c||"");if(q)return t+x.mn>+q[1]*60+ +q[2];var m=/^(\d{1,2}):(\d\d)\s*[-〜~]\s*(\d{1,2}):(\d\d)/.exec(x.h||"");if(!m)return false;var c=+m[3]*60+ +m[4];return c>+m[1]*60+ +m[2]&&t+x.mn>c-(x.k==="light"?10:30)}
function near(){IT.forEach(function(x){if(x.ll){x.km=km(S.o[1],S.o[2],x.ll[0],x.ll[1]);x.mn=mins(x.km)}else{x.km=null;x.mn=null}})}
function sunset(){var d=dd(TD),n=Math.round((d-Date.UTC(d.getUTCFullYear(),0,0))/864e5),la=S.o[1]*Math.PI/180,lo=S.o[2],
  de=23.44*Math.PI/180*Math.sin(2*Math.PI*(284+n)/365),ha=Math.acos((Math.sin(-0.833*Math.PI/180)-Math.sin(la)*Math.sin(de))/(Math.cos(la)*Math.cos(de)))*180/Math.PI,
  b=2*Math.PI*(n-81)/364,eot=9.87*Math.sin(2*b)-7.53*Math.cos(b)-1.5*Math.sin(b),t=12+ha/15-(lo-135)/15-eot/60;var h=Math.floor(t),m=Math.round((t-h)*60);if(m===60){h++;m=0}return h+":"+(m<10?"0":"")+m}

/* 12/5 雨の日でも行ける（屋根の下の所だけ）：美術館・博物館・水族館・ホールなど。紅葉・花・外の光は入れない */
function AME(x){return x.k!=="koyo"&&x.k!=="flower"&&x.k!=="light"&&/美術館|博物館|水族館|ミュージアム|科学館|プラネタリウム|館内|ホール|ドーム|屋内|室内|ギャラリー|記念館|資料館|文学館/.test((x.v||"")+" "+(x.t||""))}
function LITE(x){try{var ss=sunset().split(":"),n=new Date(Date.now()+9*36e5),now=n.getUTCHours()*60+n.getUTCMinutes()+(x.mn||0);return now>=(+ss[0]*60+ +ss[1])-90}catch(e){return true}}
function NTD(){var n=new Date(Date.now()+9*36e5);if(n.getUTCHours()>=21)n=new Date(+n+864e5);return n.toISOString().slice(0,10)}
function pick(){var L=IT.filter(function(x){
  if(S.p&&x.p!==S.p)return false;if(S.k&&x.k!==S.k&&!(x.ks&&x.ks.indexOf(S.k)>=0)&&!(S.k==="_fav"&&FAV[x.id||x.t])&&!(S.k==="_ame"&&AME(x)))return false;
  if(S.w&&PG.tabs){var tb=PG.tabs.filter(function(t){return t[0]===S.w})[0];if(tb&&tb[2]&&x[tb[2]]!==tb[3])return false}
  if(PG.near){if(x.st==="up")return false;if(S_.shut&&S_.shut(x))return false;/* 11/24 きょう休館の所は「いまから行ける」に出さない *//* 12/22 夜：21時からの「あした開いている」に、あしたが休みの所（こどもの国スケート場・水曜）ときょうで終わる所が出ていた → no＝休みと分かっている日 */if(x.no&&x.no.indexOf(NTD())>=0||x.e&&x.e<NTD())return false;if(S.m&&(x.mn==null||x.mn>S.m))return false;/* 12/15 夜の UI/UX：朝に「約15分」で点灯が16時の光が出ていた → 着く時刻が日の入りの90分より前の光・イルミは出さない */if(x.k==="light"&&!LITE(x))return false;/* 12/22 着く頃には閉まっている展示（10〜18時の会場が19時に）が残っていた → 閉まる30分前までに着けない所は出さない。光・イルミは終わる10分前。最終入場だけ分かる所は c（21時からは「あした」の並びなのでそのまま） */if(x.mn!=null&&LATE(x))return false}
  if(KT&&S.c&&na(x).indexOf(S.c)<0)return false;
  return true});
  if(PG.near)L.sort(function(a,b){return (a.km==null?1e9:a.km)-(b.km==null?1e9:b.km)});
  if(KT){if(S.d!=null)L=L.filter(kday);
    L.sort(function(a,b){return (a._fz-b._fz)||(S.w==="done"?b._t-a._t:a._t-b._t)})}
  return L}
/* 12/14 夜の競合UI/UX調べ（PC幅で開店・閉店を操作）：閉まるで日付を押すと「これから」に切り替わっていた → 閉まるの中で日付を絞る */function kday(x){return x.w===(S.w==="close"?"close":"soon")&&(S.d<0?x._fz||x._n>=14:!x._fz&&x._n===S.d)}
function saveQ(){var u=new URLSearchParams(location.search);["p","k","w"].forEach(function(k){if(S[k])u.set(k,S[k]);else u.delete(k)});if(PG.near){if(S.m)u.set("m",S.m);else u.delete("m");if(S.o)u.set("o",S.o[0])}/* 12/14 夜の UI/UX 調べ：開店の日付を選んでもURLが同じで、送った先・読み直しで日付が消えた → ?d=20261220（その先は d=later）で残す */if(KT){if(S.c)u.set("m",S.c);else u.delete("m");if(S.d==null)u.delete("d");else u.set("d",S.d<0?"later":new Date(KT0+S.d*864e5).toISOString().slice(0,10).replace(/-/g,""))}
  history.replaceState(history.state,"",location.pathname+(u.toString()?"?"+u:""))}

var DT=dd(TD);
S_.main.innerHTML='<div class="wrap"><section class="hero"><h1 class="h1t">'+esc(PG.h1)+'</h1><p class="h1p">'+esc(PG.sub||"")+'</p>'+
 '<p class="dl">'+(DT.getUTCMonth()+1)+'月'+DT.getUTCDate()+'日（'+"日月火水木金土"[DT.getUTCDay()]+'）'+(PG.dl?'<span>'+PG.dl+'</span>':"")+'</p>'+(KT?'<div class="kcal" id="kcal" role="group" aria-label="開く日で選ぶ"></div>':"")+'</section>'+
 (KT?'<section class="kft" id="kft" hidden><div class="kfh"><h2>話題の初出店</h2><small>初出店・1号店など</small></div><div class="kfs" id="kfs"></div></section>':"")+
 (PG.near?'<div class="nr"><div class="nrh"><small>出発する所</small><b id="org"></b><button id="geo2">'+S_.IC.map+'いまいる場所</button></div><div class="nro" id="orgs"></div>'+
   '<div class="nrt"><div><small>いま</small><b id="clk">--:--</b></div><div><small>日の入り</small><b id="sun">--:--</b></div><div><small>行ける所</small><b id="nn">0</b></div></div></div>':"")+
 (PG.tiles?'<div class="tiles qk">'+PG.tiles.map(function(t){return '<button data-'+t[2]+'="'+esc(t[3])+'"><small>'+esc(t[0])+'</small><b data-n="'+t[1]+'">0</b><i>→</i></button>'}).join("")+'</div>':"")+
 (PG.note?'<p class="lnote">'+PG.note+'</p>':"")+
 '<div id="sent"></div><div class="bar" id="bar">'+(PG.tabs?'<div class="seg" id="tab"></div>':"")+(PG.near?'<div class="seg" id="mseg"></div>':"")+(PG.seg===false?"":'<div class="seg" id="seg"></div>')+'<div class="chips" id="chips"></div></div>'+
 '<div class="cnt"><h3 id="ch"></h3><small id="cs"></small></div><div class="'+(KT?"kls":VIEW==="list"?"lrs":"grid")+'" id="grid"></div><div id="mr"></div>'+
 (PG.pr?'<aside class="prb" style="margin:26px 0 0;padding:14px 16px;border:1px solid rgba(128,128,128,.35);border-radius:8px"><small style="display:block;font-size:11px;letter-spacing:.12em;opacity:.7;margin-bottom:6px">'+esc(PG.pr.h)+'</small><a href="'+esc(PG.pr.u)+'" target="_blank" rel="nofollow noopener sponsored" style="display:block;font-weight:700;font-size:15px;color:inherit">'+esc(PG.pr.t)+' →</a>'+(PG.pr.n?'<p style="font-size:12px;opacity:.75;margin:6px 0 0">'+esc(PG.pr.n)+'</p>':'')+'</aside>':"")+
 (PG.also?'<nav class="also2" aria-label="あわせて見る"><small>あわせて見る</small>'+PG.also.map(function(a){return '<a href="'+esc(a[1])+'"'+(/^https:/.test(a[1])?' target="_blank" rel="nofollow noopener sponsored" data-k="1件｜作品 一覧"':"")+'>'+esc(a[0])+'<i>→</i></a>'}).join("")+'</nav>':"")+'</div>';
S_.counts(S_.main);
if(NX){(function(){var w=$(".wrap",S_.main),sec=document.createElement("section");sec.className="nxp nxktp";w.classList.add("nxw");var st=$("#sent");st.parentNode.insertBefore(sec,st.nextSibling);["#bar",".cnt","#grid","#mr"].forEach(function(q){var e=$(q,w);if(e)sec.appendChild(e)});var f=$("#kft");if(f)f.classList.add("nxp")})()}

var setSeg=$("#seg")&&S_.seg($("#seg"),[["",RG.n]].concat(PREF.filter(function(p){return IT.some(function(x){return x.p===p})}).map(function(p){return [p,p]})),S.p,function(v){S.p=v;S.n=24;sync();go(true)});
if(PG.tabs)S_.seg($("#tab"),PG.tabs.map(function(t){return [t[0],t[1]]}),S.w,function(v){/* 12/21 夜 UIUX C-2：きょうを選んでから「閉まる」を押すと日付が外れ、先の閉店まで出ていた → これから⇄閉まるでは日付を残す（0件なら0件と解除ボタン） */if(KT&&!((S.w==="soon"||S.w==="close")&&(v==="soon"||v==="close")))S.d=null;S.w=v;S.n=24;sync();go(true)});
if(PG.near){S_.seg($("#mseg"),[[30,"30分"],[60,"1時間"],[90,"1時間半"],[0,"すべて"]],String(S.m),function(v){S.m=+v;S.n=24;sync();go(true)});
  var drawOrg=function(){$("#org").textContent=S.o[0];$("#orgs").innerHTML=ORG.map(function(o){return '<button class="chip'+(o[0]===S.o[0]?" on":"")+'" data-o="'+o[0]+'">'+o[0]+'</button>'}).join("");$("#sun").textContent=sunset()};
  var setOrg=function(o){S.o=o;try{localStorage.setItem("ls_org",JSON.stringify(o))}catch(e){}near();drawOrg();sync();go(true)};
  $("#orgs").addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;setOrg(ORG.filter(function(o){return o[0]===b.dataset.o})[0])});
  $("#geo2").addEventListener("click",function(){var b=this;if(!navigator.geolocation)return;b.classList.add("wait");
    navigator.geolocation.getCurrentPosition(function(p){b.classList.remove("wait");setOrg(["いまいる場所",p.coords.latitude,p.coords.longitude])},function(){b.classList.remove("wait");b.textContent="場所が使えませんでした"},{timeout:9000,maximumAge:3e5})});
  var tick=function(){var t=new Date(Date.now()+9*36e5);$("#clk").textContent=t.getUTCHours()+":"+("0"+t.getUTCMinutes()).slice(-2)};tick();setInterval(tick,3e4);
  near();drawOrg()}
var KC={};
function kinds(){var c={};IT.forEach(function(x){if((!S.p||x.p===S.p)&&(!KT||!S.c||na(x).indexOf(S.c)>=0)&&(!KT||(x.w===S.w&&(S.d==null||kday(x))))){c[x.k]=(c[x.k]||0)+1;(x.ks||[]).forEach(function(k){if(k!==x.k)c[k]=(c[k]||0)+1})}});KC=c;return Object.keys(K).filter(function(k){return !K[k][2]&&(c[k]||(KT&&S.k===k))})}
function drawChips(){var ks=kinds(),fv=PG.fav&&Object.keys(FAV).length;$("#chips").style.display=ks.length<2&&!fv?"none":"";
  $("#chips").innerHTML='<button class="chip'+(S.k?"":" on")+'" data-g="">すべて</button>'+(fv?'<button class="chip'+(S.k==="_fav"?" on":"")+'" data-g="_fav">'+S_.IC.star+'保存</button>':"")+(function(){if(KT)return "";/* 12/21 帳面 C-3：駅＋30分で絞っても「雨の日も行ける32」のまま（府県だけで数えていた）→ 一覧と同じ絞り込みで数える */var k0=S.k;S.k="_ame";var n=pick().length;S.k=k0;return (n>=3||S.k==="_ame")?'<button class="chip'+(S.k==="_ame"?" on":"")+'" data-g="_ame" data-k="おでかけ｜雨の日も">雨の日も行ける<em>'+n+'</em></button>':""})()+
   ks.map(function(k){return '<button class="chip'+(S.k===k?" on":"")+'" data-g="'+k+'" style="--c:'+K[k][1]+'"><i></i>'+esc(K[k][0])+(KT?'<em>'+(KC[k]||0)+'</em>':"")+'</button>'}).join("")}
$("#chips").addEventListener("click",function(e){var b=e.target.closest(".chip");if(!b)return;S.k=b.dataset.g;S.n=24;sync();go(true)});
var qk=$(".tiles.qk");if(qk)qk.addEventListener("click",function(e){var b=e.target.closest("button");if(!b)return;if(b.dataset.k!=null)S.k=b.dataset.k;if(b.dataset.w!=null){S.w=b.dataset.w;var t=$("#tab");if(t)$$("button",t).forEach(function(x){if(x.dataset.v===S.w)x.click()})}if(b.dataset.p!=null){S.p=b.dataset.p}
  S.n=24;sync();go(true);scrollTo({top:$("#sent").getBoundingClientRect().top+scrollY,behavior:"smooth"})});
function sync(){drawChips();saveQ()}

function badge(x){if(x.bgs&&x.bgs.length)return '<span class="lt hc '+x.bgs[0][1]+'">'+esc(x.bgs[0][0])+'</span>';if(x.bg)return '<span class="lt'+(x.bgc?" "+x.bgc:"")+'">'+esc(x.bg)+'</span>';
  if(x.st==="now"&&S_.shut&&S_.shut(x))return '<span class="lt sh">'+(S_.shut(x)==="休みの日"?"きょうはお休み":"きょうは休館")+'</span>';if(x.st==="up"){var n=diff(TD,x.s);return '<span class="lt">'+(n<=1?"あした":n+"日後")+(x.s===x.e?"":"から")+'</span>'}
  if(x.left===0)return '<span class="lt">きょうまで</span>';if(x.left!=null&&x.left<=7)return '<span class="lt">あと'+x.left+'日</span>';if(x.st==="now")return '<span class="lt now">開催中</span>';return ""}
function when(x){if(x.d)return esc(x.d);if(!x.s)return "";return x.st==="up"?md(x.s)+(x.s===x.e?"":"から"):md(x.e)+(x.s===x.e?"":"まで")}
/* 1/2 一覧の札の場所は「館の名前・市区」まで（番地まで出て3行になり、番地の途中で折れていた）。くわしい住所は1件の中で見せる */
function sa(x){var a=String(x.a||"").replace(/[　\s]*受付[：:].*$/,"").trim(),b=a.replace(/東京都/g,"\u0001"),m=b.match(/^(.*)[\s　（(]*(?:\u0001|神奈川県|千葉県|埼玉県|茨城県|栃木県|群馬県|山梨県|大阪府|京都府|兵庫県|奈良県|滋賀県|和歌山県)(.*)$/);if(!m)return a||x.p;
var c=(m[2].match(/^(市川市|市原市|四日市市|廿日市市|東村山市|武蔵村山市|羽村市|大町市|[^市区町村\d]{1,6}郡[^\d]{1,5}?[町村]|[^市区町村\d]{1,6}市[^市区町村\d]{1,5}区|[^市区町村\d]{1,6}[市区町村])/)||[])[1];if(!c)return a;
var n=m[1].replace(/\u0001/g,"東京都").replace(/[（(]$/,"").trim();return !n?c:n.indexOf(c)>=0?n:n+"・"+c}
/* 1/2 「公式ページで確認／公式ページで確認」のように同じ言葉を2回並べない・「／」を行の頭に置かない */
function hkf(s){var p=String(s).split("／");return p.filter(function(v,i){return p.indexOf(v)===i}).join("\u2060／")}
function sub(x){return PG.near&&x.mn!=null?'<b class="mn">約'+x.mn+'分</b>・'+x.km.toFixed(x.km<10?1:0)+'km・'+esc(sa(x)):esc(sa(x))}
var cache={},nC=0;/* 12/10 最初の画面の6枚は待たずに取る */
/* 12/14 夜の競合UI/UX（Walker 型）：泊まり・一覧にも点灯の「いま点灯中／何時から／きょうは終了」（odekake.js の tenko と同じ） */
function tnk(x){var m=/^(\d{1,2}):(\d{2})\s*[-〜~]\s*(\d{1,2}):(\d{2})/.exec(x.h||"");if(!m||!x.s||!x.e||x.sh||(x.k!=="light"&&x.k!=="xmas"))return "";var n=new Date(Date.now()+324e5),d=n.toISOString().slice(0,10),t=n.getUTCHours()*60+n.getUTCMinutes();if(d<x.s||d>x.e)return "";if(x.nd&&x.nd.indexOf(d)>=0)return '<b class="lit off">きょうは点灯なし</b>';var a=+m[1]*60+(+m[2]),b=+m[3]*60+(+m[4]),bh=(+m[3]>=24?(+m[3]-24):+m[3])+":"+m[4];
 if(t>=a&&t<b||t+1440<b)return '<b class="lit on">'+(document.documentElement.classList.contains("k6")?"点灯中〜"+bh:"いま点灯中・"+bh+"まで")+'</b>';if(t<a)return '<b class="lit">'+(+m[1])+":"+m[2]+'から点灯</b>';return '<b class="lit off">きょうの点灯は終了</b>'}
/* 12/20 手本O①：料金の札。「無料」は緑、入場料などがはっきり読める時だけ「1,200円」（分からない物は出さない） */
function yen(x){if(x.yen!=null)return x.yen;if(x.f)return "無料";var t=[x.fe,x.v,x.a].filter(Boolean).join("。");var m=/(?:^|[。、\s・（(]|一般|大人|入場料|入館料|観覧料|参加費|料金|中学生以上|高校生以上)[:：\s]*([1-9]\d{0,2}(?:,\d{3})+|[1-9]\d{2,4})円/.exec(t);if(m&&!/割引|ポイント|送料|駐車/.test(t.slice(Math.max(0,m.index-6),m.index+m[0].length)))return m[1]+"円";if(/(入場|入館|観覧|参加|見学|拝観)無料|^無料/.test(t))return "無料";return ""}
function yenTag(x){var y=yen(x);return y?'<i class="yen'+(y==="無料"?" fr":"")+'">'+y+'</i>':""}
/* 1/2 同じ写真が1つの一覧に何枚も並んでいた → 最初の1枚だけ写真（おでかけと同じ） */function una(L){var U={};return L.map(function(x){if(!x.im)return x;if(!U[x.im]){U[x.im]=1;return x}var y=x._u1||(x._u1=Object.assign({},x));y.im="";y.nx=1;return y})}
function card(x){var LZ=nC++<6?'eager" fetchpriority="high':'lazy';var key=x.i+(x.nx===1?"n":"")+(PG.near?"|"+S.o[0]:"");if(cache[key])return cache[key];var a;
  var hr=x.o?"/o/"+x.o:x.sp?x.sp:(x.u||"#");
  if(VIEW==="list")a=el('<a class="lr" href="'+esc(hr)+'" data-i="'+x.i+'" style="--gc:'+x.g[1]+'">'+(x.im?'<span class="lim" style="background-color:'+(x.th?avg(x.th):"var(--chip)")+'"><img alt="" loading="'+LZ+'" onerror="this.onerror=null;if(this.src.indexOf(\'/ph/m/\')>0)this.src=this.src.replace(\'/ph/m/\',\'/ph/\');else this.remove()" src="'+sm(x)+'"></span>':"")+
   '<span class="lb2"><span class="lb">'+(x.g[0]&&x.g[0]!=="その他"?'<span class="g">'+esc(x.g[0])+'</span>':"")+'<span>'+esc(x.p)+'</span>'+badge(x)+'</span><b>'+KTW(esc(x.t))+'</b>'+(x.hk?'<small class="hk1">'+esc(hkf(x.hk))+'</small>':"")+
   '<small>'+[when(x),sub(x)].filter(Boolean).join("・")+'</small></span><i class="ch">›</i></a>');
  else a=el('<a class="cd" href="'+esc(hr)+'" data-i="'+x.i+'" style="--gc:'+x.g[1]+'"><div class="im" style="background-color:'+(x.th?avg(x.th):"var(--chip)")+'">'+(x.im?'<img alt="" loading="'+LZ+'" decoding="async" onerror="this.onerror=null;if(this.src.indexOf(\'/ph/m/\')>0)this.src=this.src.replace(\'/ph/m/\',\'/ph/\');else this.remove()" src="'+sm(x)+'">':tile(x))+(document.documentElement.classList.contains("k6")?badge(x)+yenTag(x):"")+'</div>'+
   '<div class="lb">'+(x.g[0]&&x.g[0]!=="その他"?'<span class="g">'+esc(x.g[0])+'</span>':"")+'<span>'+esc(x.p)+'</span>'+(document.documentElement.classList.contains("k6")?"":badge(x))+'</div><h4>'+KTW(esc(x.t))+'</h4><div class="dt">'+tnk(x)+(when(x)||"&nbsp;")+'</div><div class="vn">'+sub(x)+'</div></a>');
  var im=$("img",a);if(im){if(im.complete)im.classList.add("ld");else im.onload=function(){im.classList.add("ld")}}
  return cache[key]=a}
var grid=$("#grid"),first=true;
function go(anim){var L=pick(),show=L.slice(0,S.n),pr=S.p||RG.n;
  var tl=PG.tabs&&S.w?PG.tabs.filter(function(t){return t[0]===S.w})[0][1].replace(/\s\d+$/,""):(PG.near?(S.m?(S.m<60?S.m+"分":S.m/60+"時間").replace(".5時間","時間半")+"で行ける":"きょう開いている"):(PG.unit&&PG.unit!=="件"&&PG.unit!==PG.cnt?PG.unit:"ぜんぶ"));/* 12/13 夜（Astra）：夜中0時すぎに「行ける所 89」と出ていた（ほとんどは閉まっている）→ 21時〜6時は「あした行ける」と言う */var _h=new Date(Date.now()+9*36e5).getUTCHours(),NG=PG.near&&(_h>=21||_h<6);if(NG){tl=tl.replace(/で行ける$|きょう開いている$/,function(m){/* 12/23 夜 00:30枠：0時すぎは日付が変わっているので「あした」ではなく「きょう」（一覧の中身もきょうの分） */var _w=_h<6?"きょう":"あした";return m==="きょう開いている"?_w+"開いている":"で、"+_w+"行ける"});try{var _l=$("#nn").previousElementSibling;if(_l)_l.textContent=(_h<6?"きょう":"あした")+"行ける所"}catch(e){}}
  var _sg=$("#seg");$("#ch").innerHTML=(!PG.near&&_sg&&_sg.querySelectorAll("button").length<2?"":esc(pr)+"・")+esc(tl)+" <b data-n='"+L.length+"'>"+L.length+"</b>"+(PG.cnt||"件");$("#cs").textContent=S.k==="_fav"?"保存した物":S.k&&K[S.k]?K[S.k][0]:(PG.near?S.o[0]+"から近い順":"");
  if(PG.near)$("#nn").textContent=L.length;
  if(anim&&!first)S_.countUp($("#ch b"));
  /* 12/22 街・府県・種類で絞っても「これから 55」が全体の数のままで、押す前の数と中身が合わなかった → 絞った後の数にする */if(KT&&PG.tabs){var w0=S.w,d0=S.d;S.d=null;[].forEach.call(document.querySelectorAll("#tab button[data-v]"),function(b){S.w=b.dataset.v;var n=pick().length;[].forEach.call(b.childNodes,function(t){if(t.nodeType===3&&/\s\d+$/.test(t.nodeValue)&&+t.nodeValue.match(/\d+$/)[0]!==n)t.nodeValue=t.nodeValue.replace(/\d+$/,n)})});S.w=w0;S.d=d0}
  if(KT){KN=0;kcal();kfeat();grid.innerHTML=(S.d!=null?'<button class="kclr" type="button">'+(S.d<0?"2週間より先・日が未発表":kmd(KT0+S.d*864e5))+(S.w==="close"?" に閉まるお店だけ":" に開くお店だけ")+'<span>外す ×</span></button>':"")+(L.length?kgroups(show):'<div class="none">'+(S.d!=null?(S.w==="close"?"この日に閉まるお店の発表は、まだありません":"この日に開くお店の発表は、まだありません"):esc(PG.none||"この条件のお店は、いまはありません"))+'</div>')}
  else{var frag=document.createDocumentFragment();una(show).forEach(function(x){frag.appendChild(card(x))});grid.replaceChildren(frag)}
  if(!L.length&&!KT)grid.innerHTML='<div class="none" style="grid-column:1/-1">'+esc(PG.none||"この条件の物は、いまはありません")+'</div>';
  /* 1/1 季節が終わって1件も無いページ（紅葉・クリスマスケーキ）が「この条件の…ありません」だけで行き止まりだった → 終わった事と次に見る所を言う */
  var KO={koyo:["この秋の紅葉は終わりました。つぎの秋にまた更新します。",[["おでかけを見る","/odekake"],["イルミネーションを見る","/illumination"]]],cake:["クリスマスケーキの予約は終わりました。つぎの秋にまた更新します。",[["バレンタインの催しを見る","/valentine"],["いちご狩りを見る","/ichigo"]]],toshikoshi:["除夜の鐘と年越しの催しは終わりました。つぎの冬にまた更新します。",[["初詣を見る","/hatsumode"],["おでかけを見る","/odekake"]]],christmas:["クリスマスの催しは終わりました。つぎの冬にまた更新します。",[["イルミネーションを見る","/illumination"],["おでかけを見る","/odekake"]]]}[location.pathname.split("/")[1].split("-")[0].replace(/\.html$/,"")];
  if(!IT.length&&KO&&!KT)grid.innerHTML='<div class="none" style="grid-column:1/-1">'+KO[0]+KO[1].map(function(a){return '<a class="dlk" href="'+a[1]+'" style="display:block;margin-top:14px;text-decoration:underline;text-underline-offset:4px">'+a[0]+'</a>'}).join("")+'</div>';
  $("#mr").innerHTML=L.length>S.n?'<button class="more">もっと見る（'+S.n+' / '+L.length+(PG.cnt||"件")+'を表示中）</button>':"";
  if(anim&&!RM)$$(".cd,.lr,.kgp",grid).forEach(function(c,k){var n=c.getBoundingClientRect();if(n.top<innerHeight+40)c.animate([{opacity:0,transform:"translateY(12px)"},{opacity:1,transform:"none"}],{duration:380,delay:Math.min(k,8)*30,easing:"cubic-bezier(.2,.9,.25,1)",fill:"backwards"})});
  if(anim){var top=$("#sent").getBoundingClientRect().top+scrollY;if(scrollY>top)scrollTo({top:top,behavior:"smooth"})}
  first=false}
$("#mr").addEventListener("click",function(e){if(e.target.closest(".more")){S.n+=24;go(false)}});
var KU={};function kgroups(L){KU={};var G=[],m={};L.forEach(function(x){var k=x._fz?"z"+x.d.split("予定")[0]:"d"+x._t;/* 1/2 日が変わった店（名前の番号は前の日のまま）で「1/4（月）」の見出しが2回出ていた */if(!m[k]){m[k]={x:x,l:[]};G.push(m[k])}m[k].l.push(x)});
  return G.map(function(g){var x=g.x,n=x._n,lf=x._fz?"日は未発表":S.w==="soon"?(n<=0?"きょう":n===1?"あした":"あと"+n+"日"):S.w==="done"?(n===0?"きょう開いた":n===-1?"きのう開いた":(-n)+"日前に開いた"):(n<0?"閉店しました":n===0?"きょう閉店":"あと"+n+"日で閉店");
    return '<section class="kgp"><div class="kgh"><b>'+(x._fz?esc(x.d.split("予定")[0])+"予定":kmd(x._t))+'</b><span class="kl'+(S.w==="soon"&&!x._fz&&n<=7?" hot":"")+'">'+lf+'</span><small>'+g.l.length+'店</small></div><div class="kbx'+(S.w==="close"?" off":"")+'">'+
     (NX?kchain(g.l):g.l).map(function(x){if(x.ch)return kchrow(x);var hr=x.sp||x.u||"#",y=x;if(NX&&x.im){if(KU[x.im]){y={k:x.k,g:x.g}}else KU[x.im]=1}var hk=NX&&x.hk&&!/^同じ日に|お知らせより|の発表より）/.test(x.hk)?x.hk:"";if(K9&&hk)hk=k9hk(x.t,hk);if(hk)hk=hkf(hk);return '<a class="krw'+(NX&&(y.im||(K9&&y._t!=null))?" kphr":"")+'" href="'+esc(hr)+'" data-i="'+x.i+'">'+kth(y,"kth")+'<span class="ktx"><b>'+KTW(esc(x.t))+'</b>'+(hk?'<span class="kin">'+esc(hk)+'</span>':'')+'<small><em><i style="background:'+x.g[1]+'"></i>'+esc(x.g[0]||x.k)+'</em><span>'+esc(kpl(x))+'</span>'+(ksp(x)?'<span class="ksp">'+esc(x.bg)+'</span>':x.bg==="期間限定"?'<span class="ksp kpo">期間限定</span>':"")+'</small></span><i class="ch" aria-hidden="true">›</i></a>'}).join("")+'</div></section>'}).join("")}
function kchain(L){var B={},out=[];L.forEach(function(x){var b=kbr(x.t);if(b)(B[b]=B[b]||[]).push(x)});
  L.forEach(function(x){var b=kbr(x.t),G=b&&B[b];if(G&&G.length>=3){if(G[0]===x)out.push({ch:1,b:b,l:G})}else out.push(x)});return out}
function kchrow(c){var x=c.l[0],ps={};c.l.forEach(function(y){var k=kpl(y);ps[k]=1});var pl=Object.keys(ps);
  return '<details class="kch"><summary class="krw">'+kth({k:x.k,g:x.g},"kth")+'<span class="ktx"><b>'+esc(c.b)+'<span class="kcn">'+c.l.length+'店</span></b><small><em><i style="background:'+x.g[1]+'"></i>'+esc(x.g[0]||x.k)+'</em><span>'+esc(pl.slice(0,2).join("／")+(pl.length>2?" ほか":""))+'</span></small></span><i class="ch" aria-hidden="true">›</i></summary>'+
   '<div class="kcl">'+c.l.map(function(y){return '<a href="'+esc(y.sp||y.u||"#")+'" data-i="'+y.i+'"><b>'+esc(y.t)+'</b><small>'+esc(kpl(y))+'</small></a>'}).join("")+'</div></details>'}
/* 12/22 住所の字をそろえるのは1回だけ（押すたびに全部の店で計算し直していた） */function na(x){return x._na||(x._na=String(x.a||"").normalize("NFKC"))}
function kcal(){var c=$("#kcal");if(!c)return;var so=IT.filter(function(x){return x.w===(S.w==="close"?"close":"soon")&&(!S.p||x.p===S.p)/* 12/21 夜 UIUX C-2：日付の札の数が種類・街の絞り込みを見ておらず「きょう 1店」を押すと0件だった → 同じ条件で数える */&&(!S.k||x.k===S.k||(x.ks&&x.ks.indexOf(S.k)>=0)||(S.k==="_fav"&&FAV[x.id||x.t]))&&(!S.c||na(x).indexOf(S.c)>=0)}),h="";
  for(var i=0;i<14;i++){var t=KT0+i*864e5,d=new Date(t),w=d.getUTCDay(),n=so.filter(function(x){return !x._fz&&x._n===i}).length;
    h+='<button type="button" class="kd'+(w===6?" sat":w===0?" sun":"")+(n?"":" zero")+(S.d===i?" on":"")+'" data-d="'+i+'" aria-pressed="'+(S.d===i)+'"><small>'+(i===0?"きょう":i===1?"あした":KWD[w])+'</small><b>'+d.getUTCDate()+'</b><i>'+(n?n+"店":"")+'</i></button>'}
  var lt=so.filter(function(x){return x._fz||x._n>=14}).length;if(lt)h+='<button type="button" class="kd later'+(S.d===-1?" on":"")+'" data-d="-1" aria-pressed="'+(S.d===-1)+'"><small>その先</small><b>›</b><i>'+lt+'店</i></button>';
  var sl=c.scrollLeft;c.innerHTML=h;c.scrollLeft=sl}
function kfeat(){var f=$("#kft");if(!f)return;/* 12/13 競合くらべ✕「1画面目の写真の広さ 0.02（競合の真ん中 0.5）」→ 話題の初出店（写真）を店名の窓より上＝1画面目へ *//* 12/17 夜 C-23：初出店を後から（0.7秒・2秒）店名の窓の上へ動かしていて、検索と日付が初画面の外へ押され画面も跳ねた → 動かさない（検索・日付が先、初出店はその下） */var u={},L=IT.filter(function(x){return x.w==="soon"&&ksp(x)&&(!S.p||x.p===S.p)}).sort(function(a,b){return (b.im?1:0)-(a.im?1:0)||(a._fz-b._fz)||a._t-b._t}).slice(0,10);
  /* 1/2：初出店が少ない日は札が1枚だけで、パソコンでは右が真っ白だった → 5店に足りない時は、写真のあるこれからの店を日の近い順に足し、題も中身に合わせる */
  var hz=L.length<5;if(hz){var has={};L.forEach(function(x){has[x.i]=1});L=L.concat(IT.filter(function(x){return x.w==="soon"&&x.im&&!has[x.i]&&(x._fz||x._n>=0)&&(!S.p||x.p===S.p)}).sort(function(a,b){return (a._fz-b._fz)||a._t-b._t})).slice(0,10).sort(function(a,b){return (a._fz?1:0)-(b._fz?1:0)||a._t-b._t})}
  f.querySelector("h2").textContent=hz?"これから開くお店":"話題の初出店";f.querySelector("small").textContent=hz?"写真で見る":"初出店・1号店など";
  f.hidden=!L.length;$("#kfs").innerHTML=L.map(function(x){var y=x;if(x.im&&u[x.im]){y={};for(var k in x)y[k]=x[k];y.im=null}else if(x.im)u[x.im]=1;var n=x._n;
    return '<a class="kfc" href="'+esc(x.sp||x.u||"#")+'" data-i="'+x.i+'">'+kth(y,"kph")+'<span class="kbg">'+esc(x.bg)+'</span><span class="kcd">'+(x._fz?esc(x.d.split("予定")[0])+"予定":n<=0?"きょう":n===1?"あした":"あと"+n+"日")+'</span><span class="kfb2"><b>'+KTW(esc(x.t))+'</b><small>'+(x._fz?"":kmd(x._t)+"・")+esc(kpl(x))+'</small></span></a>'}).join("")}
if(KT){$("#kcal").addEventListener("click",function(e){var b=e.target.closest(".kd");if(!b)return;var i=+b.dataset.d;S.d=S.d===i?null:i;/* 12/16 夜の調べ⑥：日付を押すと種類（カフェ等）が外れていた → 種類は残す（0件なら0件と出す） */S.n=24;
    if(S.w!=="soon"&&S.w!=="close"){var tb=$('#tab button[data-v="soon"]');if(tb){tb.click()}else{S.w="soon";sync();go(true)}}else{sync();go(true)}
    if(S.d!=null)setTimeout(function(){scrollTo({top:$("#sent").getBoundingClientRect().top+scrollY,behavior:RM?"auto":"smooth"})},60)});
  grid.addEventListener("click",function(e){if(e.target.closest(".kclr")){S.d=null;S.n=24;sync();go(true)}});
  $("#kft").addEventListener("click",function(e){var a=e.target.closest(".kfc");if(!a||e.metaKey||e.ctrlKey)return;e.preventDefault();openItem(BYI[a.dataset.i],$(".kph",a))})}
if(KT)window.TNKT_CITY=function(c){S.c=c?String(c).normalize("NFKC"):"";S.n=24;if(S.c&&!pick().length&&S.d!=null)S.d=null;if(S.c&&!pick().length&&S.w==="soon"){var tb=$('#tab button[data-v="done"]');if(tb){tb.click();return S.c}}sync();go(true);return S.c};window.TNKT_CITY0=function(){return S.c||""};
if(KT&&S.c&&!pick().length&&S.w==="soon"){var _tb=$('#tab button[data-v="done"]');if(_tb)_tb.click()}
sync();go(false);
/* 12/9 印が画面の下にある時（開いた直後など）も「貼り付き」になり、上に戻すと一覧が跳ねていた → 印が上へ抜けた時だけ */new IntersectionObserver(function(e){$("#bar").classList.toggle("stuck",!e[0].isIntersecting&&e[0].boundingClientRect.top<0)}).observe($("#sent"));

/* 1件の板 */
/* 12/27 駅の順位を読んだ後の次の1つ：同じ府県の、ほかの駅の順位を3本 */
function rkNear(x){if(x.k!=="eki"||!/^\/ranking/.test(location.pathname))return "";
  var L=IT.filter(function(y){return y!==x&&y.k==="eki"&&y.p===x.p&&y.id}).slice(0,3);
  return L.length?'<div class="lks"><h3>'+esc(x.p)+'のほかの駅の順位</h3>'+L.map(function(y){return '<a href="/ranking?i='+esc(y.id)+'" data-rk="'+esc(y.i)+'" data-k="ランキング｜ほかの路線"><span><b>'+esc(y.t)+'</b></span><i>›</i></a>'}).join("")+'</div>':""}
document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("[data-rk]");if(!a||e.metaKey||e.ctrlKey||!BYI[a.dataset.rk])return;e.preventDefault();openItem(BYI[a.dataset.rk])});
function openItem(x,from){if(!x)return;var mq=encodeURIComponent(x.mq||((x.v||x.t)+" "+(x.a||x.p))),big="";
  if(x.big)big=x.big;else if(x.s&&x.e){big=x.st==="up"?"あと"+diff(TD,x.s)+"日で始まります":x.left===0?"きょうまで":"終わりまで あと"+x.left+"日"}
  var tot=x.s&&x.e?Math.max(1,diff(x.s,x.e)):0,pc=tot&&x.st==="now"?Math.max(0,Math.min(tot,diff(x.s,TD)))/tot:0;
  S_.sheet((x.im?'<div class="pim" style="background-color:'+(x.th?avg(x.th):"var(--chip)")+'"><img src="'+img(x)+'" alt=""></div>':'<div class="pim0"></div>')+'<div class="bd" style="--gc:'+x.g[1]+'">'+
   '<div class="lb">'+(x.g[0]&&x.g[0]!=="その他"?'<span class="g">'+esc(x.g[0])+'</span>':"")+'<span>'+esc(x.p)+(x.a?'・'+esc(x.a):"")+'</span></div><h2>'+KTW(esc(x.t))+'</h2>'+(x.hk?'<p class="hk">'+esc(x.hk)+'</p>':"")+
   (x.s&&x.e?'<div class="per"><div class="row"><span>'+md(x.s)+'</span><span>'+md(x.e)+'</span></div><div class="tr"><i data-w="'+pc.toFixed(3)+'" style="background:'+x.g[1]+'"></i>'+(x.st==="now"?'<b style="left:'+(pc*100)+'%;border-color:'+x.g[1]+'"></b>':"")+'</div><div class="big">'+esc(big)+'</div></div>':big?'<div class="per"><div class="big">'+esc(big)+'</div></div>':"")+
   (PG.near&&x.mn!=null?'<div class="nrb"><b>約'+x.mn+'分</b><span>'+esc(S.o[0])+'から '+x.km.toFixed(1)+'km（直線距離からの目安）</span></div>':"")+
   (x.rows&&x.rows.length?'<dl class="kv">'+x.rows.map(function(r){return '<dt>'+esc(r[0])+'</dt><dd>'+esc(r[1])+'</dd>'}).join("")+'</dl>':"")+
   (x.ds?'<p class="ds">'+esc(x.ds)+'</p>':"")+(x.body?(SD&&/^\/ranking/.test(location.pathname)?'<div class="bdy rkx">'+rkBody(x.body,x.eki?x.links:0):'<div class="bdy">'+esc(x.body))+'</div>':"")+
   (x.links&&x.links.length?'<div class="lks"><h3>'+esc(x.lh||"近くの宿")+'</h3>'+x.links.map(function(l){return '<a href="'+esc(l[1])+'"'+(x.eki?' data-k="駅の近くの土地｜'+esc(l[0])+'"':'')+(/^\//.test(l[1])?"":' target="_blank" rel="nofollow noopener sponsored"')+'><span><b>'+esc(l[0])+'</b><small>'+esc(l[2]||"")+'</small></span>'+(l[3]?'<em>'+esc(l[3])+'</em>':"")+'<i>›</i></a>'}).join("")+(x.lnote?'<p class="cr">'+esc(x.lnote)+'</p>':"")+'</div>':"")+(SD&&/^\/ranking/.test(location.pathname)&&(x.k==="ie"||x.k==="hito"||x.eki/* 12/31 駅の順位（いちばん人が来る）だけ、相談への道が無かった */||/住宅地|地価|基準地|公示|人口|万円\/㎡/.test((x.t||"")+(x.body||"")))?(function(){var m=x.links&&x.links[0]&&/\/machi\/([\w-]+)/.exec(x.links[0][1]),nm=m?x.links[0][0]:"";return '<a class="sdc" href="/moushikomi?lite=1'+(m?'&machi='+m[1]:'')+'&want='+encodeURIComponent("査定してほしい")+'" data-k="相談へ｜まちランキング">'+'<small>'+(x.eki?'この沿線で、':nm?esc(nm)+'などで、':'')+'家を売る・住み替えるなら</small><b>今の家がいくらか、無料で相談</b><em>名字だけ・約1分・売るか決めていなくても大丈夫</em><i aria-hidden="true">→</i></a>'})():"")+
   rkNear(x)+'<div class="acts">'+(x.u?'<a class="pr" href="'+esc(x.u)+'" target="_blank" rel="noopener">'+esc(x.ub||"公式で確かめる")+'</a>':"")+(x.nomap?"":'<a href="https://www.google.com/maps/'+(PG.near&&x.ll?'dir/?api=1&origin='+S.o[1]+','+S.o[2]+'&destination='+x.ll[0]+','+x.ll[1]+'&travelmode=transit':'search/?api=1&query='+mq)+'" target="_blank" rel="noopener">'+(PG.near?"行き方":"地図で開く")+'</a>')+
   (x.o?'<a href="/o/'+x.o+'">くわしいページ</a>':x.sp?'<a href="'+esc(x.sp)+'">くわしいページ</a>':'<button data-share="1">送る</button>')+(PG.fav?'<button class="fv'+(FAV[x.id||x.t]?" on":"")+'" data-fav="1">'+S_.IC.star+'<span>'+(FAV[x.id||x.t]?"保存した":"保存")+'</span></button>':"")+'</div>'+
   (x.cr?'<p class="cr">写真：'+(x.cu?'<a href="'+esc(x.cu)+'" target="_blank" rel="noopener">'+esc(x.cr)+'</a>':esc(x.cr))+'</p>':"")+(x.src?'<p class="cr">出どころ：<a href="'+esc(x.src)+'" target="_blank" rel="noopener">公式の発表</a></p>':"")+'</div>',from,function(box){
     var f=$("[data-fav]",box);if(f)f.onclick=function(){var k=x.id||x.t;if(FAV[k])delete FAV[k];else FAV[k]=1;favSave();try{var _u=x.o?"/o/"+x.o:x.sp,_L=JSON.parse(localStorage.getItem("tn_saved")||"[]").filter(function(z){return z.u!==_u});if(FAV[k]&&_u)_L.push({u:_u,t:String(x.t).slice(0,60),k:x.sp&&/^\/kaiten\//.test(x.sp)?"k":"o",s:x.s||(x.id&&/^\d{8}/.test(x.id)?x.id.slice(0,4)+"-"+x.id.slice(4,6)+"-"+x.id.slice(6,8):""),e:x.e||(x.id&&/^\d{8}/.test(x.id)?x.id.slice(0,4)+"-"+x.id.slice(4,6)+"-"+x.id.slice(6,8):"")});localStorage.setItem("tn_saved",JSON.stringify(_L.slice(-80)))}catch(_e){}f.classList.toggle("on",!!FAV[k]);$("span",f).textContent=FAV[k]?"保存した":"保存";drawChips()}})}
grid.addEventListener("click",function(e){var a=e.target.closest(".cd,.lr,.krw,.kcl a");if(!a||a.dataset.i==null||e.metaKey||e.ctrlKey)return;e.preventDefault();openItem(BYI[a.dataset.i],$(".im,.lim,.kth",a))});
var k0=Q.get("i");if(k0){var x0=IT.filter(function(x){return x.id===k0})[0];if(x0)setTimeout(function(){openItem(x0)},300)}
/* 12/27 投稿の「4位より下は」から来た人が、ランキングの頭に着いて探すしかなかった（SNS から53回・半分まで読んだのは3回）→ #r89 なら、その路線の順位を全部開いて出す */
var RKN=PG.id==="ranking"||/^\/ranking/.test(location.pathname)?/^#r(\d+)$/.exec(HS0):null;
if(RKN&&!k0){var xr=IT.filter(function(x){return (x.d||"").indexOf("No."+RKN[1]+"・")===0})[0];
  if(xr)setTimeout(function(){openItem(xr);var d=$("#shc details.rkm");if(d)d.open=true},300)}
S_.onNav(function(a){if(a==="top")scrollTo({top:0,behavior:"smooth"});else if(a==="list")scrollTo({top:$("#sent").getBoundingClientRect().top+scrollY,behavior:"smooth"});else if(a==="geo"){var g=$("#geo2");if(g)g.click()}else if(a.indexOf("w=")===0){var b=$('#tab button[data-v="'+a.slice(2)+'"]');if(b)b.click();S_.navCur(a)}else if(a==="fav"){S.k="_fav";S.w="";S.n=24;sync();go(true);S_.navCur(a);scrollTo({top:$("#sent").getBoundingClientRect().top+scrollY,behavior:"smooth"})}});
/* 11/22 見本 kn：開店閉店の絞り込みが3段→「種類」はたたんで、件数の横の「種類で絞る」で開く */
/* 11/22 kn：いまから行けるの長い説明は1行にたたむ */
if(document.documentElement.classList.contains("lk-kn")){var _ln=$(".lnote");if(_ln&&_ln.textContent.length>60){var _mk=function(t,h){var d=document.createElement("details");d.className="lnd";d.innerHTML='<summary>'+t+'</summary>';var p=document.createElement("p");p.innerHTML=h;d.appendChild(p);return d},
 /* 12/28 初詣：大晦日の夜の電車は「出かける前に読むこと」に入れると気づかれないので、別の行に出す */
 _h=_ln.innerHTML.split("<br><b>大晦日の夜の電車（各社の公式発表）</b><br>"),_d=_mk(PG.near?"かかる時間・開いている時間は目安です":"出かける前に読むこと",_h[0]);_ln.replaceWith(_d);
 if(_h[1])_d.before(_mk("大晦日の夜、朝まで動く電車・動かない電車",_h[1]))}}
if((PG.tabs||PG.near)&&document.documentElement.classList.contains("lk-kn")&&$("#chips")){var _bar=$("#bar"),_cs=$("#cs");if(!S.k)_bar.classList.add("kf");
  if(_cs){var kb=document.createElement("button");kb.type="button";kb.className="kfb";kb.textContent="種類で絞る";_cs.parentNode.insertBefore(kb,_cs);
    kb.addEventListener("click",function(){_bar.classList.toggle("kf");kb.classList.toggle("on",!_bar.classList.contains("kf"))});kb.classList.toggle("on",!_bar.classList.contains("kf"))}}
if(PG.tabs)S_.navCur("w="+S.w);S_.ready();
})();
