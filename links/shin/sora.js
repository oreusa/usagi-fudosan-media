var TNK={ka:new RegExp("^/(okaimono|nesage|otoku|furusato|kau|kaimawari|tanka|hatsuuri|cake|present)"),od:new RegExp("^/(o\\/|odekake|illumination|koyo|ima|tomari|hatsumode|christmas|toshikoshi|kawaru|setsubun|ebisu|ume|ichigo|hina|tondo|dezome|tenrankai|yuki|valentine|tokubetsu)"),ie:new RegExp("^/(nenmatsu|machi|jikka|kaitai|chika|uru|ikura|moushikomi|gyosha|sagasu|shindan|akiya|fudosan|koe|ranking|townnotes|ie\\b)")};/*KBN 自動：kbn.json から。手で直さない*/
/* 12/1 owner「4分野ごっちゃ・初見は戻り方も分からない・死ぬほどお洒落に幻想的に」→ 見本 ?mihon=4（この端末で覚える・?mihon=0 で外す）
   4冊のノート：おでかけ＝夕焼け・家と土地＝朝の青空・おかいもの＝木もれ日・開店閉店＝藤色の黄昏。ノートごとの本物の空（雲は流れる）＋色＋「いまここ」＋下のバーに「ホーム」。
   夜は今の星空（shin.js stars）の下に、そのノートの色の大気の光をにじませるだけ。関東 akari site/shin/sora.js は写し（片方を直したら必ずもう片方へ） */
(function(){
var D=document,H=D.documentElement;
if(window.__sora)return;window.__sora=1;
var P0=location.pathname.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,"");
var K=/^\/?$|^\/cover\d?$/.test(P0)?"top":TNK.ka.test(P0)?"ka":TNK.od.test(P0)?"od":/^\/kaiten/.test(P0)?"kt":TNK.ie.test(P0)?"ie":"top";
var NM={od:"おでかけ",ie:"家と土地",ka:"おかいもの",kt:"開店閉店"};
var COL={od:["#E0613A","#FF9D73"],ie:["#2F66D9","#7FA6FF"],ka:["#14936F","#5ED3AE"],kt:["#8656D9","#B892FF"],top:["#8656D9","#B892FF"]};
var LIST={od:"/odekake",ie:"/fudosan-list",ka:"/okaimono",kt:"/kaiten"};
var deep=/^\/(o|kaiten|machi)\/./.test(P0);
var NZ=(function(){var p=new Uint8Array(512),s=1337,i,j,t;for(i=0;i<256;i++)p[i]=i;for(i=255;i>0;i--){s=(s*16807)%2147483647;j=s%(i+1);t=p[i];p[i]=p[j];p[j]=t}for(i=0;i<256;i++)p[i+256]=p[i];
  function v(x,y){return p[p[x&255]+(y&255)]/255}function f(t){return t*t*(3-2*t)}
  function n(x,y){var xi=Math.floor(x),yi=Math.floor(y),xf=f(x-xi),yf=f(y-yi),a=v(xi,yi),b=v(xi+1,yi),c=v(xi,yi+1),d=v(xi+1,yi+1);return a+(b-a)*xf+(c-a)*yf+(a-b-c+d)*xf*yf}
  return function(x,y,o){o=o||6;var t=0,a=.5,fr=1,m=0;for(var i=0;i<o;i++){t+=a*n(x*fr,y*fr);m+=a;a*=.5;fr*=2.03}return t/m}})();
function hx(h){return [parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)]}
function ss(a,b,x){var t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)}
function rgba(c,a){var r=hx(c);return "rgba("+r[0]+","+r[1]+","+r[2]+","+a+")"}
/* 雲：低い解像度で描いてなめらかに拡大。横につなぎ目が出ないように左右をまぜる（流しても切れ目なし） */
function clouds(P,w,h,seed){var cw=Math.max(120,Math.round(w/3)),ch=Math.max(80,Math.round(h/3)),c=D.createElement("canvas");c.width=cw;c.height=ch;var x=c.getContext("2d"),im=x.createImageData(cw,ch),A=im.data;
  var L=hx(P.cl[0]),M=hx(P.cl[1]),S=hx(P.cl[2]),sx=P.cirrus?2.2:3.2,sy=P.cirrus?9:6.5;
  function dn(u,v){var d=NZ(u,v,6);if(P.cirrus)d=d*.6+.4*NZ(u*3.5,v*.6,4);return d}
  function dt(u,v){var t=u/sx;return dn(u+seed,v)*(1-t)+dn(u-sx+seed,v)*t}
  for(var j=0;j<ch;j++){var yy=j/ch,bm=ss(P.band[0]-.12,P.band[0]+.08,yy)*(1-ss(P.band[1]-.08,P.band[1]+.12,yy));
    for(var i=0;i<cw;i++){var u=i/cw*sx,vv=yy*sy+seed*.7,d=dt(u,vv),a=ss(P.cov,P.cov+.2,d)*bm,k=(j*cw+i)*4;if(a<.004){A[k+3]=0;continue}
      var lit=Math.max(0,Math.min(1,(d-dt(u,vv+.18))*6+.5)),m2=ss(P.cov+.05,P.cov+.35,d);
      for(var q=0;q<3;q++){var base=S[q]+(M[q]-S[q])*lit;A[k+q]=base+(L[q]-base)*m2*lit}A[k+3]=Math.min(255,a*235)}}
  x.putImageData(im,0,0);return c}
function bloom(x,w,h,s,k){var X0=s[0]*w,Y0=s[1]*h,R=Math.max(w,h);[[R*.9,.28],[R*.38,.45],[R*.12,.7],[R*.035,.95]].forEach(function(z){var g=x.createRadialGradient(X0,Y0,0,X0,Y0,z[0]);g.addColorStop(0,rgba(s[2],z[1]*s[3]*k));g.addColorStop(1,rgba(s[2],0));x.fillStyle=g;x.fillRect(0,0,w,h)})}
function rays(x,w,h,s){var X0=s[0]*w,Y0=s[1]*h,L=Math.hypot(w,h)*1.2;x.save();x.globalCompositeOperation="screen";
  for(var i=0;i<9;i++){var an=Math.PI*(.52+i*.055)+Math.sin(i*7.3)*.03,wd=.02+((i*37)%5)*.008,g=x.createLinearGradient(X0,Y0,X0+Math.cos(an)*L,Y0+Math.sin(an)*L);g.addColorStop(0,rgba(s[2],.14));g.addColorStop(1,rgba(s[2],0));x.fillStyle=g;x.beginPath();x.moveTo(X0,Y0);x.lineTo(X0+Math.cos(an-wd)*L,Y0+Math.sin(an-wd)*L);x.lineTo(X0+Math.cos(an+wd)*L,Y0+Math.sin(an+wd)*L);x.fill()}x.restore()}
function cv(cls){var c=D.createElement("canvas");if(cls)c.className=cls;return c}
function size(c,w,h,d){c.width=Math.round(w*d);c.height=Math.round(h*d);var x=c.getContext("2d");x.setTransform(d,0,0,d,0,0);x.imageSmoothingQuality="high";return x}

var css=D.createElement("style");
css.textContent=[
/* 12/23 前の形の皮のページ（おかいものの品物ごと・見つかりませんのページ）は中身に重なりの順が無く、題と説明が空の後ろにかくれて読めなかった → 中身を空の前に */"html.sora body>.v4,html.sora body>.w{position:relative;z-index:1}",
"#sora{position:absolute;left:0;right:0;top:0;z-index:0;pointer-events:none;overflow:hidden;will-change:transform;-webkit-mask-image:linear-gradient(180deg,#000 0,#000 52%,transparent 100%);mask-image:linear-gradient(180deg,#000 0,#000 52%,transparent 100%)}",
"#sora canvas{position:absolute;left:0;top:0;width:100%;height:100%}",
"#sora .sol2{position:absolute;inset:0;will-change:transform}","#sora canvas.cl{animation:sora-drift 160s linear infinite}",
"@keyframes sora-drift{to{transform:translate3d(-50%,0,0)}}",
"html.sora{--glow:var(--sora)}",
"html.sora header.top .brand b,html.sora .lt,html.sora h1{text-shadow:0 0 18px var(--sora-halo)}",
"html.sora{--sora-halo:rgba(255,255,255,.75)}html.sora.nt{--sora-halo:rgba(0,0,10,.6)}",
/* 12/19 第3案の6：空が終わった下も白にせず空色を薄くつなぐ（ガラスが透けて見えるため）。ロゴの枠と白い丸は owner 16:31「枠いらない・中途半端」で外した（明るさは shin.css で全ページ） */
"html.sotop:not(.nt){background:radial-gradient(40% 12% at 15% 45%,rgba(147,190,255,.5),transparent 70%),radial-gradient(35% 10% at 90% 62%,rgba(255,196,214,.4),transparent 70%),radial-gradient(45% 12% at 70% 80%,rgba(186,226,255,.5),transparent 70%),linear-gradient(180deg,#cddff6 0,#dde8f7 35%,#e8eff9 70%,#eef2fa 100%)!important}html.sotop:not(.nt) body{background:transparent}",
".soh{display:flex;align-items:center;gap:8px;margin:6px 0 0;position:relative;z-index:2}",
".soh a,.soh span{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 14px;border-radius:99px;font-size:13px;font-weight:500;text-decoration:none}",
".soh .sb{padding-left:10px;background:var(--card,rgba(255,255,255,.8));border:1px solid rgba(29,29,31,.1);color:inherit;}",
"html.nt .soh .sb{background:rgba(22,22,34,.62);border-color:rgba(255,255,255,.12)}",
".soh .sb svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}",
".soh .st{font-weight:600;color:color-mix(in oklab,var(--sora) 74%,#000);background:#fff;border:1px solid color-mix(in oklab,var(--sora) 30%,transparent)}",
"html.nt .soh .st{background:#17161f;color:var(--sora)}",
".soh .st i{width:7px;height:7px;border-radius:9px;background:var(--sora);box-shadow:0 0 10px var(--sora)}",
".soh .sx{margin-left:auto;padding:0 4px;font-size:12.5px;opacity:.8;text-decoration:underline;text-underline-offset:3px;color:inherit}",
".soh>*{margin:0!important;flex:none}",
"html.sora .bar.m2b{background:transparent!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;box-shadow:none!important;transition:background .25s}",
/* 12/20 19:52 owner「関西・すべてとかのやつ切れてる？」：貼り付いた帯が薄く、題の帯との間にすき間・チップの上下が縁で切れて見えた → 全幅のすりガラス（白85%）・上下10px・下に細い線・右端は薄くなって横に流せると分かる */"html.sora .bar.m2b.sostk{background:rgba(255,255,255,.85)!important;-webkit-backdrop-filter:blur(18px) saturate(1.4)!important;backdrop-filter:blur(18px) saturate(1.4)!important;padding-top:8px!important;padding-bottom:10px!important;box-shadow:0 1px 0 rgba(20,30,60,.1)!important}","html.sora .bar.m2b.sostk .chips{margin-top:0!important}","html.sora .bar.m2b .chips{-webkit-mask-image:linear-gradient(90deg,#000 86%,transparent);mask-image:linear-gradient(90deg,#000 86%,transparent);padding-top:3px!important;padding-bottom:3px!important}",
"html.sora.nt .bar.m2b.sostk{background:rgba(10,12,24,.85)!important;box-shadow:0 1px 0 rgba(255,255,255,.1)!important}",
"html.sora .bar.m2b .seg{background:rgba(255,255,255,.82)!important}",
"html.sora.nt .bar.m2b .seg{background:rgba(22,22,34,.85)!important}",
".nav a.soho{flex:0 0 52px}",
".nav a.soho.cur::before{background:#fff;box-shadow:0 0 10px #fff}"
].join("\n");
D.head.appendChild(css);
H.classList.add("sora");
function setCol(){var n=H.classList.contains("nt");H.style.setProperty("--sora",COL[K][n?1:0])}
setCol();

/* いまここ：‹ ホーム（1件のページは ‹ そのノートの一覧）＋ノートの名前 */
var BK='<svg viewBox="0 0 24 24"><path d="m15 6-6 6 6 6"/></svg>';
function strip(){var hd=D.querySelector("header.top");if(!hd||D.querySelector(".soh")||K==="top")return;
  var s=D.createElement("div");s.className="soh";
  s.innerHTML=deep?'<a class="sb" href="'+LIST[K]+'">'+BK+NM[K]+'の一覧</a><span class="st"><i></i>'+NM[K]+'</span><a class="sx" href="/">ホームへ</a>'
                  :'<a class="sb" href="/">'+BK+'ホーム</a><span class="st"><i></i>'+NM[K]+'</span>';
  hd.parentNode.insertBefore(s,hd.nextSibling)}
/* 下のバー：一番左に「ホーム」 */
function home(){var nv=D.getElementById("nav");if(!nv||nv.querySelector(".soho"))return;var a=D.createElement("a");a.href="/";a.className="soho"+(K==="top"?" cur":"");if(K==="top")a.setAttribute("aria-current","page");/* 12/22 UIUX C-1：ホームだけ今いる所（aria-current）が0だった */
  a.innerHTML='<svg viewBox="0 0 24 24"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/></svg><span>ホーム</span>';nv.insertBefore(a,nv.firstChild)}

/* 空：12/1 owner「奥行きがあるよう繊細で綺麗・雪とか空」「季節ごとに」「色分けはかるく（細い線だけ）」→ 見本と同じ「季節の空」。
   空・薄い巻雲（流れる）・遠い山・近い山（ふちにノートの色の細い線）・季節の粒（冬＝雪の結晶／春＝花びら／夏＝光の粒・夜は蛍／秋＝もみじ）。
   月で季節が変わる（12〜2冬・3〜5春・6〜8夏・9〜11秋）。?kisetsu=haru などで見比べ（この端末で覚える）。夜は同じ景色の夜（星・月）。
   空が画面の外・タブが裏・動きを減らす設定の時は粒を止める */
var SEASON=(function(){var m=new Date().getMonth()+1;return m<=2||m===12?"fuyu":m<=5?"haru":m<=8?"natsu":"aki"})();
/* 12/6 21:45 owner「季節のやつ もっとオシャレに作り直してみせろ」「ロゴ暗くない？」→ 見本 ?sora3=1（この端末で覚える・?sora3=0 で外す）：
   空を「冬の朝（青→淡い桃）」「冬の夜（オーロラの帯・大きな月・山すその街の灯）」に、雪を半分の細かさに、トップは景色を見せる余白と季節の一文、ロゴは白い丸の上に */
var S3=0;try{var q3=location.search.match(/[?&]sora3=(0|1)/);if(q3)localStorage.setItem("tn_sora3",q3[1]);S3=localStorage.getItem("tn_sora3")==="1"}catch(e){}if(S3)H.classList.add("s3");
try{(function(){var q=location.search.match(/[?&]kisetsu=(haru|natsu|aki|fuyu)/);if(q)localStorage.setItem("tn_kisetsu",q[1]);var v=localStorage.getItem("tn_kisetsu");if(v)SEASON=v})()}catch(e){}
var SZN={
 fuyu:{d:[[0,'#6F98D3'],[.38,'#A9C4E8'],[.7,'#DCE7F5'],[1,'#F4F7FB']],n:[[0,'#03060F'],[.45,'#0A1530'],[.75,'#16284D'],[1,'#22385F']],
   far:['#AAC0E0','#DCE8F6'],near:['#809AC4','#D6E2F2'],farN:['#3C507D','#283A64'],nearN:['#1A2646','#141E3A'],cap:'#FFFFFF',capN:'#BED0F5',cir:200,parts:[['f',800],['sn',3600]]},
 haru:{d:[[0,'#5E8FD0'],[.38,'#93B6E3'],[.66,'#CFDCF0'],[.86,'#F1E1E8'],[1,'#F8EBEF']],n:[[0,'#06070F'],[.45,'#141831'],[.75,'#262A48'],[1,'#36324F']],
   far:['#A9AFCB','#E2DEEA'],near:['#E7B9C8','#F4E1E8'],farN:['#454A6A','#2E3352'],nearN:['#3A2A40','#22182A'],cap:'#FFF2F6',capN:'#D8C6E0',cir:150,haze:1,parts:[['p',7000],['f2',7000]]},
 natsu:{d:[[0,'#1E5FBF'],[.4,'#4C93E0'],[.74,'#B9DBF6'],[1,'#F2F9FE']],n:[[0,'#02050C'],[.45,'#07142E'],[.75,'#0E2347'],[1,'#173158']],
   far:['#8DB1CF','#D7E8F4'],near:['#5E8F95','#D2E6E6'],farN:['#22385A','#182A48'],nearN:['#0E1E2C','#0A1622'],cap:'#EAF6F6',capN:'#8FB3D8',cir:110,glare:1,parts:[['mote',7000],['ho',9000]]},
 aki:{d:[[0,'#2F63B6'],[.42,'#7FA6DB'],[.76,'#E3EAF2'],[1,'#F9F7F3']],n:[[0,'#04060E'],[.45,'#0D1630'],[.75,'#1B2648'],[1,'#2A3152']],
   far:['#B4BCC9','#ECEFF3'],near:['#9A9196','#E8E3E1'],farN:['#3A4868','#283450'],nearN:['#2A2230','#1E1A26'],cap:'#FBF3EA',capN:'#C8C0D8',cir:170,parts:[['m',9000],['f2',8000]]}};
/* ノートの色：近い山のふちの細い線だけ（左→右に2色） */
var RG={top:['#7FE0C8','#B7A4F2'],od:['#F6C66B','#F29E4C'],ie:['#2BB3A3','#3A86C8'],ka:['#9BE27A','#2BB38A'],kt:['#C9A8FF','#8F6BE8']};
if(S3){SZN.fuyu.d=[[0,'#7EA2D6'],[.32,'#B3CAEA'],[.6,'#E2E6F3'],[.8,'#F5E3E7'],[1,'#FBF3F1']];SZN.fuyu.n=[[0,'#02061A'],[.42,'#0A1636'],[.72,'#182A57'],[1,'#2E3C6C']];SZN.fuyu.parts=[['f',1800],['sn',7600]]}
var NBD=1;
function lowc(w,h){var c=D.createElement("canvas");c.width=Math.max(1,Math.round(w));c.height=Math.max(1,Math.round(h));return c}
function rnd(seed){var s=seed>>>0||1;return function(){s=(s*1664525+1013904223)>>>0;return s/4294967296}}
function mixh(a,b,t){var A=hx(a),B=hx(b);return "#"+A.map(function(v,i){return ("0"+Math.round(v+(B[i]-v)*t).toString(16)).slice(-2)}).join("")}
function crystal(seed,sz){var c=lowc(sz,sz),x=c.getContext("2d"),r=rnd(seed),R=sz*.46,i,a;x.translate(sz/2,sz/2);x.lineCap="round";
  var br=[],nb=2+(r()*2|0);for(i=0;i<nb;i++)br.push([.3+.55*(i+r()*.6)/nb,.18+r()*.22,.9+r()*.3]);var tipw=r()<.5;
  for(a=0;a<6;a++){x.save();x.rotate(a*Math.PI/3);x.strokeStyle="rgba(255,255,255,.95)";x.lineWidth=sz/44;x.beginPath();x.moveTo(0,0);x.lineTo(R,0);x.stroke();
    x.lineWidth=sz/60;br.forEach(function(b){var bx=R*b[0],bl=R*b[1]*(1-b[0]*.5);[-1,1].forEach(function(s){x.beginPath();x.moveTo(bx,0);x.lineTo(bx+Math.cos(b[2])*bl,s*Math.sin(b[2])*bl);x.stroke()})});
    if(tipw){x.beginPath();x.moveTo(R*.86,-R*.06);x.lineTo(R,0);x.lineTo(R*.86,R*.06);x.stroke()}x.restore()}
  x.fillStyle="rgba(255,255,255,.9)";x.beginPath();for(a=0;a<6;a++){var an=a*Math.PI/3;x.lineTo(Math.cos(an)*R*.12,Math.sin(an)*R*.12)}x.fill();return c}
function petal(seed,sz){var c=lowc(sz,sz),x=c.getContext("2d"),r=rnd(seed),w=sz*.28,h=sz*.44;x.translate(sz/2,sz/2);
  x.beginPath();x.moveTo(0,h);x.bezierCurveTo(w*1.4,h*.4,w*1.1,-h*.75,w*.25,-h*.95);x.lineTo(0,-h*.72);x.lineTo(-w*.25,-h*.95);x.bezierCurveTo(-w*1.1,-h*.75,-w*1.4,h*.4,0,h);
  var g=x.createLinearGradient(0,h,0,-h);g.addColorStop(0,"#F7B9CB");g.addColorStop(.6,"#FCE1E9");g.addColorStop(1,"#FFF3F6");x.fillStyle=g;x.fill();
  x.strokeStyle="rgba(230,150,175,.35)";x.lineWidth=sz/80;x.beginPath();x.moveTo(0,h*.9);x.quadraticCurveTo(w*.1*(r()-.5),0,0,-h*.6);x.stroke();return c}
function momiji(seed,sz){var c=lowc(sz,sz),x=c.getContext("2d"),r=rnd(seed),R=sz*.42,cols=["#C8402C","#D9582E","#E57C2F","#E9A23B","#B5352C"],col=cols[r()*5|0],pts=[],a;x.translate(sz/2,sz*.55);
  var LB=[[-90,1],[-48,.9],[-6,.68],[30,.42]];
  for(a=-200;a<=20;a+=2){var th=a*Math.PI/180,rr=.25;[-1,1].forEach(function(s){LB.forEach(function(l){var d=Math.abs(((a-(s>0?l[0]:-180-l[0]))+540)%360-180);rr=Math.max(rr,l[1]*Math.max(0,1-d/19)*(1-.04*Math.sin(d*1.4)))})});pts.push([Math.cos(th)*R*rr,Math.sin(th)*R*rr])}
  x.beginPath();x.moveTo(0,R*.15);pts.forEach(function(p){x.lineTo(p[0],p[1])});x.closePath();var g=x.createRadialGradient(0,-R*.2,R*.1,0,-R*.2,R);g.addColorStop(0,mixh(col,"#F6C26B",.35));g.addColorStop(1,col);x.fillStyle=g;x.fill();
  x.strokeStyle="rgba(120,30,20,.35)";x.lineWidth=sz/90;[-90,-48,-132,-6,-174].forEach(function(la){var t=la*Math.PI/180;x.beginPath();x.moveTo(0,0);x.lineTo(Math.cos(t)*R*.7,Math.sin(t)*R*.7);x.stroke()});
  x.strokeStyle=mixh(col,"#5A2A1A",.4);x.lineWidth=sz/50;x.beginPath();x.moveTo(0,0);x.lineTo(R*.05,R*.4);x.stroke();return c}
function softDot(sz){var c=lowc(sz,sz),x=c.getContext("2d"),g=x.createRadialGradient(sz/2,sz/2,0,sz/2,sz/2,sz/2);g.addColorStop(0,"rgba(255,255,255,1)");g.addColorStop(.45,"rgba(255,255,255,.85)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,sz,sz);return c}
function glowDot(sz,col){var c=lowc(sz,sz),x=c.getContext("2d"),g=x.createRadialGradient(sz/2,sz/2,0,sz/2,sz/2,sz/2),q=hx(col),s=q[0]+","+q[1]+","+q[2];g.addColorStop(0,"rgba(255,255,240,1)");g.addColorStop(.12,"rgba("+s+",.9)");g.addColorStop(.4,"rgba("+s+",.25)");g.addColorStop(1,"rgba("+s+",0)");x.fillStyle=g;x.fillRect(0,0,sz,sz);return c}
/* 季節の景色（12/1 owner「季節に合わせて山や海、色んな要素・クオリティ高め」）
   冬＝雪の連峰＋雪をかぶった針葉樹の森／春＝霞む遠山＋桜の丘／夏＝海（水平線・島・入道雲・光る波）／秋＝青い遠山＋紅葉の山。
   山肌は1点ずつ（谷すじの凹凸に右上から光）、森は木の房を1つずつ描く。一番手前のふちにノートの色の細い線。 */
function scSS(a,b,x){var t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t)}
function scLerp(a,b,t){return [a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t]}
var SC_UP=0;
function scRidge(W,h,seed,base,amp,mode){base-=SC_UP;var r=rnd(seed),A=[],k,X,Y=[],ex=mode==="alp"?1.1:mode==="roll"?2.2:1.3;for(k=1;k<=(mode==="alp"?16:48);k++)A.push([k,r()*6.283,1/Math.pow(k,ex)*(k<3?.5:1)]);
  for(X=0;X<=W;X++){var y=0;for(var i=0;i<A.length;i++){var q=A[i];if(mode==="roll"&&q[0]>7)break;y+=q[2]*(q[0]<(mode==="alp"?2:4)?Math.sin(6.283*q[0]*X/W+q[1]):(.55-Math.abs(Math.sin(3.1416*q[0]*X/W+q[1]))))}Y.push(h*base-h*amp*y)}return Y}
/* 谷すじ：縦に伸びた尾根形のノイズ（1-|2n-1|） */
function scRel(x,d,s){var v=0,a=.55,f=1;for(var i=0;i<4;i++){var n=NZ(x*.028*f+s,d*.045*f+s*1.7,1);v+=a*(1-Math.abs(2*n-1));a*=.5;f*=2.1}return v/1.03}
/* 1点ずつ塗る山肌。pal(lit,d,rel,i,o) で色。光＝谷すじの左右の差＋稜線の傾き */
function scFace(W,h,Y,seed,pal,fog,fd){var top=Math.max(0,Math.floor(Math.min.apply(null,Y))-2),cw=Math.round(W),ch=Math.max(1,h-top),c=lowc(cw,h),x=c.getContext("2d"),im=x.createImageData(cw,ch),A=im.data,o=[0,0,0],i,j;
  var SL=[];for(i=0;i<=cw;i++){var a=Y[Math.max(0,i-4)],b=Y[Math.min(Y.length-1,i+4)];SL.push(Math.max(-1,Math.min(1,(b-a)/8*1.6)))}
  for(j=0;j<ch;j++){var yy=top+j;for(i=0;i<cw;i++){var d=yy-Y[i],k=(j*cw+i)*4;if(d<-1.5){A[k+3]=0;continue}var dd=Math.max(0,d);
      var r0=scRel(i,dd,seed),rl=scRel(i-1.5,dd,seed),rr=scRel(i+1.5,dd,seed),lit=Math.max(0,Math.min(1,.5+(rr-rl)*2.6+SL[i]*.45*Math.exp(-dd/60)));
      pal(lit,dd,r0,i,o);if(fog){var f=fog[1]*scSS(0,fog[2],dd);o[0]+=(fog[0][0]-o[0])*f;o[1]+=(fog[0][1]-o[1])*f;o[2]+=(fog[0][2]-o[2])*f}
      var al=Math.min(1,Math.max(0,d+1.5)/2);if(fd)al*=1-scSS(fd[0],fd[1],yy/h);A[k]=o[0];A[k+1]=o[1];A[k+2]=o[2];A[k+3]=al*255}}
  x.putImageData(im,0,top);return c}
/* なだらかな丘の地（森の下地） */
function scHill(x,W,h,Y,c0,c1){x.beginPath();x.moveTo(0,h);for(var i=0;i<=W;i++)x.lineTo(i,Y[i]+1);x.lineTo(W,h);x.closePath();var m=Math.min.apply(null,Y),g=x.createLinearGradient(0,m,0,m+h*.25);g.addColorStop(0,c0);g.addColorStop(1,c1);x.fillStyle=g;x.fill()}
/* 木の房を1つずつ：上の列ほど小さく（遠い）。col(i,y)→[影,色,光] */
function scCrowns(x,W,h,Y,seed,R0,R1,depth,col,shape){var r=rnd(seed),m=Math.min.apply(null,Y),y,i;
  for(y=0;y<depth;){var t=y/depth,R=R0+(R1-R0)*t,sp=R*1.25;for(i=-R+r()*sp;i<W+R;i+=sp*(.7+r()*.6)){var cy=Y[Math.max(0,Math.min(W,i|0))]+y+R*(.2+r()*.5);var C=col(i,cy,r);if(!C)continue;
      if(shape==="tri"){var th=R*(2.2+r()*1.4),tw=R*.95;x.fillStyle=C[0];x.beginPath();x.moveTo(i,cy-th);x.lineTo(i+tw,cy+R*.3);x.lineTo(i-tw,cy+R*.3);x.closePath();x.fill();
        x.fillStyle=C[2];for(var s=0;s<3;s++){var ty=cy-th+th*(.12+s*.3),w2=tw*(.3+s*.28);x.beginPath();x.moveTo(i-w2*.1,ty);x.lineTo(i+w2,ty+th*.14);x.lineTo(i+w2*.1,ty+th*.1);x.lineTo(i-w2*.6,ty+th*.12);x.closePath();x.fill()}}
      else{x.fillStyle=C[0];x.beginPath();x.arc(i+R*.18,cy+R*.22,R*1.02,0,6.283);x.fill();x.fillStyle=C[1];x.beginPath();x.arc(i,cy,R*.92,0,6.283);x.fill();
        x.fillStyle=C[2];x.beginPath();x.arc(i+R*.28,cy-R*.32,R*.48,0,6.283);x.fill()}}
    y+=R*(.75+.25*t)}}
function scRim(x,Y,rg,nt,a,dy){if(!rg)return;var W=Y.length-1,lg=x.createLinearGradient(0,0,W,0);lg.addColorStop(0,rg[0]+"00");lg.addColorStop(.2,rg[0]);lg.addColorStop(.8,rg[1]);lg.addColorStop(1,rg[1]+"00");dy=dy||0;
  x.beginPath();for(var i=0;i<=W;i++)i?x.lineTo(i,Y[i]+dy):x.moveTo(0,Y[0]+dy);x.strokeStyle=lg;x.save();x.filter="blur(3px)";x.globalAlpha=(nt?.5:.4)*(a||1);x.lineWidth=3.5;x.stroke();x.restore();x.globalAlpha=(nt?.9:.85)*(a||1);x.lineWidth=1;x.stroke();x.globalAlpha=1}
function scUp(c,W,h){var o=lowc(W*NBD,h*NBD),x=o.getContext("2d");x.imageSmoothingQuality="high";x.drawImage(c,0,0,W*NBD,h*NBD);return o}
function scRGB(c){return "rgb("+(c[0]|0)+","+(c[1]|0)+","+(c[2]|0)+")"}
/* 重ねた山なみ（奥ほど空の色に溶ける）。山の影の面は平らな三角で（右上から光） */
function scPeaks(Y){var P=[],n=Y.length,i;for(i=6;i<n-6;i++){var m=1;for(var k=-6;k<=6;k++)if(Y[i+k]<Y[i]){m=0;break}if(m&&(!P.length||i-P[P.length-1]>8))P.push(i)}return P}
function scLayer(x,W,h,Y,c0,c1,o){o=o||{};var m=Math.min.apply(null,Y),M=Math.max.apply(null,Y),i;
  x.beginPath();x.moveTo(0,h);for(i=0;i<=W;i++)x.lineTo(i,Y[i]);x.lineTo(W,h);x.closePath();var g=x.createLinearGradient(0,m,0,M+h*.12);g.addColorStop(0,c0);g.addColorStop(1,c1);x.fillStyle=g;x.fill();
  if(o.shade){var sc0=lowc(W,h),y0=x;x=sc0.getContext("2d");var P=scPeaks(Y);x.fillStyle=o.shade;P.forEach(function(p,j){var v=p;while(v>0&&Y[v-1]>=Y[v])v--;var L=p-v;if(L<4)return;x.beginPath();x.moveTo(v,Y[v]);for(var q=v;q<=p;q++)x.lineTo(q,Y[q]);
      var dy=Math.max(h*.03,(Y[v]-Y[p])*1.2);x.quadraticCurveTo(p-L*.2,Y[p]+dy*.5,p-L*.55,Y[v]+dy*.35);x.lineTo(v,Y[v]+2);x.closePath();x.fill()});x=y0;x.save();x.globalCompositeOperation="source-atop";x.filter="blur(1.2px)";x.drawImage(sc0,0,0);x.restore()}
  if(o.rim){x.beginPath();for(i=0;i<=W;i++)i?x.lineTo(i,Y[i]+.6):x.moveTo(0,Y[0]+.6);x.strokeStyle=o.rim;x.lineWidth=1;x.stroke()}
  if(o.mist){var g2=x.createLinearGradient(0,(m+M)/2,0,M+h*o.mist[1]);g2.addColorStop(0,o.mist[0]+"00");g2.addColorStop(1,o.mist[0]+(o.mist[2]||"D0"));x.fillStyle=g2;x.fillRect(0,(m+M)/2,W,h)}}
/* 木：tree(x,y,size,kind,colors) */
function scTree(x,X,Y,s,k,C,r){if(k==="fir"){var th=s*2.4,tw=s*.8;x.fillStyle=C[0];x.beginPath();x.moveTo(X,Y-th);x.lineTo(X+tw,Y);x.lineTo(X-tw,Y);x.closePath();x.fill();
    if(C[1]){x.fillStyle=C[1];for(var t=0;t<3;t++){var ty=Y-th+th*(.1+t*.3),w2=tw*(.25+t*.3);x.beginPath();x.moveTo(X,ty);x.lineTo(X+w2,ty+th*.16);x.lineTo(X+w2*.15,ty+th*.1);x.closePath();x.fill()}}return}
  x.fillStyle=C[2]||C[0];x.fillRect(X-.4,Y-s*.6,.8,s*.6);var n=k==="saku"?6:4;for(var i=0;i<n;i++){var a=r()*6.283,d=s*.45*r();x.fillStyle=C[i%2?1:0];x.beginPath();x.arc(X+Math.cos(a)*d,Y-s*.95+Math.sin(a)*d*.7,s*(.42+r()*.25),0,6.283);x.fill()}
  if(C[3]){x.globalAlpha=.45;x.fillStyle=C[3];x.beginPath();x.arc(X+s*.22,Y-s*1.15,s*.22,0,6.283);x.fill();x.globalAlpha=1}}
function scRow(x,W,Y,seed,s0,s1,gap,k,cols,dy,skip){var r=rnd(seed);for(var X=r()*gap;X<W;X+=gap*(.4+r()*1.2)){if(skip&&skip(X,r))continue;var s=s0+(s1-s0)*r();scTree(x,X,Y[Math.min(W,X|0)]+(dy||0)+r()*2,s,k,cols[r()*cols.length|0],r)}}
/* 段になった針葉樹（枝の段ごとに雪が乗る・右上から光） */
function scFir(x,X,Y,s,C,r){var th=s*3.1,n=5+(r()*3|0),t;x.fillStyle=C[0];x.fillRect(X-s*.07,Y-s*.5,s*.14,s*.5);
  for(t=0;t<n;t++){var u=t/(n-1),ty=Y-th+th*u*.9,tw=s*(.16+u*.84)*(.88+r()*.24),tt=th/n*1.35;
    x.fillStyle=C[t%2?0:1];x.beginPath();x.moveTo(X,ty-tt*.4);x.quadraticCurveTo(X+tw*.5,ty+tt*.18,X+tw,ty+tt*.6);x.lineTo(X+tw*.3,ty+tt*.5);x.lineTo(X-tw*.3,ty+tt*.52);x.lineTo(X-tw,ty+tt*.6);x.quadraticCurveTo(X-tw*.5,ty+tt*.18,X,ty-tt*.4);x.fill();
    x.fillStyle=C[2];x.beginPath();x.moveTo(X,ty-tt*.4);x.quadraticCurveTo(X+tw*.48,ty+tt*.12,X+tw*.96,ty+tt*.52);x.quadraticCurveTo(X+tw*.5,ty+tt*.3,X+tw*.05,ty-tt*.12);x.quadraticCurveTo(X-tw*.35,ty+tt*.24,X-tw*.8,ty+tt*.48);x.quadraticCurveTo(X-tw*.42,ty+tt*.08,X,ty-tt*.4);x.fill()}}
function scFirs(x,W,Y,seed,s0,s1,gap,cols,skip){var r=rnd(seed);for(var X=r()*gap;X<W;X+=gap*(.35+r()*1.1)){if(skip&&skip(X,r))continue;scFir(x,X,Y[Math.min(W,X|0)]+1+r()*2,s0+(s1-s0)*r(),cols[r()*cols.length|0],r)}}
function TL(nx,W,h,Yn){return;/* 山すその街の灯（TOWN NOTE の「街」）：ところどころ集まって、あたたかい色で小さく光る */var rl=rnd(91);nx.save();nx.globalCompositeOperation="lighter";
      for(var lx=0;lx<W;lx+=3){var den=NZ(lx*.008,4,2);if(den<.38||rl()>(den-.3)*1.3)continue;var ly=Yn[Math.min(Yn.length-1,lx|0)]-3-rl()*rl()*h*.07,lr=.5+rl()*.8,lc=rl()<.8?"255,200,130":"210,225,255";
        var lg=nx.createRadialGradient(lx,ly,0,lx,ly,lr*7);lg.addColorStop(0,"rgba("+lc+",.3)");lg.addColorStop(1,"rgba("+lc+",0)");nx.fillStyle=lg;nx.fillRect(lx-lr*7,ly-lr*7,lr*14,lr*14);nx.fillStyle="rgba("+lc+",.95)";nx.beginPath();nx.arc(lx,ly,lr*.7,0,6.283);nx.fill()}nx.restore()}
/* 1/2 ホーム以外は、手前の木を昼だけ うすくする：相談の用紙・初売りの表・一覧の絞り込みの字が、木と重なって読めなかった（見張り＝kigi.js） */
function scene(w,h,nt,season,rg,up){SC_UP=up||0;var TA=nt||/^\/?$|^\/cover\d?$/.test(P0)?1:.26;var W=Math.round(w*1.3),far=lowc(W,h),near=lowc(W,h),fx=far.getContext("2d"),nx=near.getContext("2d"),sea=null,X;
  if(season==="fuyu"){/* 12/6 owner「季節のやつもっとリアルでお洒落に」：雪山は1点ずつ（日の当たる面・青い影・岩の筋・奥ほど空にかすむ）、木は段になった針葉樹に雪 */
    var FC=nt?[26,44,82]:[214,226,243];
    /* 1点ずつ塗るのは軽くするため 1/3（奥）・1/2.4（手前の山）の大きさで描いて広げる */
    var face=function(Y,sd,pal,fog,k){var w3=Math.round(W/k),h3=Math.round(h/k),o=[];for(var q=0;q<=w3;q++)o.push(Y[Math.min(Y.length-1,Math.round(q*k))]/k);return scFace(w3,h3,o,sd,pal,fog)};
    var snowP=function(dk){return function(lit,d,r0,i,o){var sh=nt?[40,56,96]:[128,152,196],li=nt?[156,174,216]:[255,251,247],rk=nt?[20,28,52]:[86,100,128];
      var c=scLerp(sh,li,Math.pow(lit,.75)),rock=Math.max(0,Math.min(1,(r0-.6)*4.2))*scSS(3,26,d)*(1-lit*.55);c=scLerp(c,rk,rock*(.62-dk*.3));c=scLerp(c,sh,scSS(0,90,d)*.3);o[0]=c[0];o[1]=c[1];o[2]=c[2]}};
    var Y1=scRidge(W,h,9,.58,.13,"alp"),Y2=scRidge(W,h,17,.67,.075,"alp");
    fx.save();fx.imageSmoothingQuality="high";fx.globalAlpha=nt?.85:.9;fx.drawImage(face(Y1,3,snowP(1),[FC,.85,50],3),0,0,W,h);fx.globalAlpha=1;
    fx.drawImage(face(Y2,7,snowP(.5),[FC,.7,50],2.4),0,0,W,h);fx.restore();
    var mg=fx.createLinearGradient(0,h*(.62-SC_UP),0,h*(.8-SC_UP));mg.addColorStop(0,"rgba("+FC+",0)");mg.addColorStop(1,"rgba("+FC+","+(nt?.85:.75)+")");fx.fillStyle=mg;fx.fillRect(0,0,W,h);
    var Yn=scRidge(W,h,23,.78,.022,"roll");scLayer(nx,W,h,Yn,nt?"#2A3A62":"#FAFCFF",nt?"#18243F":"#D8E3F2",{rim:nt?"rgba(200,215,250,.28)":"rgba(255,255,255,.95)"});
    var TF=nt?[["#0B1426","#122039","#6F82B0"]]:[["#1E3440","#2B4552","#FFFFFF"],["#21383F","#2F4A4E","#F6F9FF"]],TFar=nt?[["#1A2847","#22325A","#5A6C98"]]:[["#7D93AC","#8FA4BA","#F2F6FC"]];
    scRim(nx,Yn,rg,nt,.7,0);
    scFirs(fx,W,Y2.map(function(v){return v+h*.012}),31,1.6,2.6,4,TFar,function(X){return NZ(X*.015,3,2)<.5});
    nx.globalAlpha=TA;scFirs(nx,W,Yn,4,4,8.5,8,TF,function(X){return NZ(X*.02,1,2)<.4});scFirs(nx,W,Yn.map(function(v){return v+6}),6,6,12,11,TF,function(X){return NZ(X*.022,5,2)<.52});nx.globalAlpha=1
    if(S3&&nt&&K!=="top")TL(nx,W,h,Yn)}
  else if(season==="haru"){var F=nt?"#262A48":"#F3E4EC";
    scLayer(fx,W,h,scRidge(W,h,7,.6,.08,"mtn"),nt?"#3E4466":"#C8CBE4",nt?"#2E3454":"#DCD6EA",{rim:nt?"rgba(220,210,240,.25)":"rgba(255,255,255,.6)",mist:[F,.07]});
    var Ym=scRidge(W,h,13,.68,.045,"roll");scLayer(fx,W,h,Ym,nt?"#3A3650":"#E6CDDC",nt?"#2A2840":"#EBD9E3",{rim:nt?"rgba(230,210,235,.25)":"rgba(255,255,255,.7)",mist:[F,.05]});
    var SK=nt?[["#5E5070","#6E6080","#2A2232","#8A7A9C"]]:[["#F2BACB","#F8D0DC","#8C6A6E","#FFF2F6"],["#EDAFC2","#F6C6D4","#8C6A6E","#FFFFFF"]];
    scRow(fx,W,Ym,21,2,3.2,5,"saku",SK,1,function(X){return NZ(X*.03,2,2)<.45});
    var Yn=scRidge(W,h,31,.76,.03,"roll");scLayer(nx,W,h,Yn,nt?"#2A3040":"#D3E2BC",nt?"#1F2434":"#BBD0A6",{rim:nt?"rgba(230,230,240,.2)":"rgba(255,255,255,.8)"});
    var GR=nt?[["#1A2030","#222A3A","#14181F"]]:[["#93B27E","#A9C592","#5F6E52"]];
    scRim(nx,Yn,rg,nt,.75,0);nx.globalAlpha=TA;scRow(nx,W,Yn,8,4.5,8,11,"saku",SK,2,function(X,r){return r()<.12});scRow(nx,W,Yn,9,3.5,5.5,26,"ki",GR,2.5);nx.globalAlpha=1;if(S3&&nt&&K!=="top")TL(nx,W,h,Yn)}
  else if(season==="natsu"){var hz=Math.round(h*(.64-SC_UP)),x=fx,r=rnd(77);
    if(!nt){/* 入道雲：ノイズで形を作る（上はもくもく・底は平ら）。光は右上から、底は青い影 */
      var cw=Math.round(W*.42),ch=Math.round(h*.2),cl=lowc(cw,ch),cx=cl.getContext("2d"),im=cx.createImageData(cw,ch),A=im.data;
      for(var j=0;j<ch;j++)for(var i=0;i<cw;i++){var u=i/cw,v=j/ch,dome=Math.sqrt(Math.max(0,1-Math.pow((u-.5)/.5,2)))*(.62+.3*NZ(u*3.2+5,.5,2)),top=1-dome;
        var n=NZ(i*.03+11,j*.03,3),n2=NZ(i*.09,j*.09,2),dn=(v-top)*2.6+(n-.5)*1.0+(n2-.5)*.18+scSS(top+.12,top+.3,v)*.9,al=scSS(0,.18,dn)*scSS(1,.9,v)*scSS(0,.1,u)*scSS(1,.9,u);if(al<.01){A[(j*cw+i)*4+3]=0;continue}
        var gx=NZ((i+3)*.03+11,(j-3)*.03,3)-n,lit=Math.max(0,Math.min(1,.7+gx*5-(v-top)*1.1)),k=(j*cw+i)*4,sh=[168,186,218],wt=[255,255,255],c=scLerp(sh,wt,lit);c=scLerp(c,[196,212,236],scSS(.7,1,v)*.6);
        A[k]=c[0];A[k+1]=c[1];A[k+2]=c[2];A[k+3]=al*255}
      cx.putImageData(im,0,0);/* 雲の中の小さな穴は、ぼかした同じ雲を下に敷いてふさぐ */x.save();x.filter="blur(5px)";x.drawImage(cl,W*.08,hz-ch-2);x.drawImage(cl,W*.08,hz-ch-2);x.restore();x.drawImage(cl,W*.08,hz-ch-2)}
    [[.56,.82,13,nt?"#15284A":"#93B3CC"],[.06,.2,6,nt?"#18294C":"#A6C1D6"]].forEach(function(s){x.fillStyle=s[3];x.beginPath();x.moveTo(W*s[0],hz);for(X=W*s[0]|0;X<=W*s[1];X++){var u=(X-W*s[0])/(W*(s[1]-s[0])),e=Math.pow(Math.sin(u*3.1416),.7)*(1+.15*Math.sin(u*19));x.lineTo(X,hz-e*s[2])}x.lineTo(W*s[1],hz);x.fill()});
    var sg=x.createLinearGradient(0,hz,0,h);if(nt){sg.addColorStop(0,"#26395F");sg.addColorStop(.25,"#14264A");sg.addColorStop(1,"#0A1530")}else{sg.addColorStop(0,"#A9CDEA");sg.addColorStop(.1,"#6BA6D8");sg.addColorStop(.45,"#3079BC");sg.addColorStop(1,"#2163A6")}x.fillStyle=sg;x.fillRect(0,hz,W,h-hz);
    for(var k=0;k<70;k++){var tt=Math.pow(k/70,1.8),yy=hz+2+tt*(h-hz),aa=(nt?.05:.13)*(.4+tt);x.fillStyle=nt?"rgba(160,180,230,"+aa+")":"rgba(255,255,255,"+aa+")";for(var s=0;s<8;s++){var sw=6+r()*36*(.3+tt);x.fillRect(r()*W,yy,sw,.5+tt*1.1)}}
    var hl=x.createLinearGradient(0,hz-3,0,hz+6);hl.addColorStop(0,"rgba(255,255,255,0)");hl.addColorStop(.5,nt?"rgba(150,170,220,.22)":"rgba(255,255,255,.6)");hl.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=hl;x.fillRect(0,hz-3,W,9);
    var Yh=[];for(X=0;X<=W;X++)Yh.push(hz);scRim(nx,Yh,rg,nt,.75);if(S3&&nt&&K!=="top")TL(nx,W,h,Yh.map(function(v){return v-2}));sea={hz:hz,gx:nt?w*.87:w*.78}}
  else{var F=nt?"#1B2648":"#ECEFF4";
    scLayer(fx,W,h,scRidge(W,h,9,.58,.09,"mtn"),nt?"#34416A":"#B3BED3",nt?"#26304F":"#CDD4E2",{rim:nt?"rgba(200,210,240,.25)":"rgba(255,255,255,.55)",mist:[F,.06]});
    var Ym=scRidge(W,h,15,.66,.07,"mtn");scLayer(fx,W,h,Ym,nt?"#3A2E44":"#C98F72",nt?"#2A2236":"#D9B49C",{rim:nt?"rgba(230,200,200,.2)":"rgba(255,236,220,.6)",mist:[F,.05,"B0"]});
    var Yn=scRidge(W,h,23,.74,.05,"mtn");var fg=nx.createLinearGradient(0,0,W,0);if(nt){fg.addColorStop(0,"#2A1E2C");fg.addColorStop(1,"#22202E")}else{fg.addColorStop(0,"#8A4436");fg.addColorStop(.35,"#94583C");fg.addColorStop(.65,"#864234");fg.addColorStop(1,"#946640")}
    scLayer(nx,W,h,Yn,"#000","#000",{});nx.globalCompositeOperation="source-atop";nx.fillStyle=fg;nx.fillRect(0,0,W,h);var dg=nx.createLinearGradient(0,Math.min.apply(null,Yn),0,h*.95);dg.addColorStop(0,"rgba(60,20,20,0)");dg.addColorStop(1,nt?"rgba(10,8,16,.6)":"rgba(70,32,28,.6)");nx.fillStyle=dg;nx.fillRect(0,0,W,h);nx.globalCompositeOperation="source-over";
    var AK=nt?[["#1C1420","#2A1E2C","#120C14","#3A2A3A"],["#1A1620","#28222E","#120C14","#383040"]]:[["#93362A","#B44A36","#4E2A22","#D97A5E"],["#A2552C","#C46E3A","#4E2A22","#E29A68"],["#A27A36","#C49A4C","#4E3622","#E2C07A"],["#4E5A3A","#626E46","#3A3020","#86955E"]];
    scRim(nx,Yn,rg,nt,.8,0);nx.globalAlpha=TA;scRow(nx,W,Yn,11,3.5,6.5,6,"ki",AK,2);scRow(nx,W,Yn,12,4,7,7,"ki",AK,8);scRow(nx,W,Yn,13,4.5,8,8,"ki",AK,15);nx.globalAlpha=1;if(S3&&nt&&K!=="top")TL(nx,W,h,Yn)}
  SC_UP=0;return {far:scUp(far,W,h),near:scUp(near,W,h),sea:sea}}
/* 夏の海の光る波：太陽（夜は月）の真下に、きらっと光っては消える短い光（奥ほど細かく・手前ほど広く） */
function scGlints(n){var r=rnd(3),G=[];for(var i=0;i<n;i++){var u=r()+r()+r()-1.5;G.push({t:r(),o:u,f:1.2+r()*2.4,p:r()*6.283})}return G}
function scGlint(BX,sea,w,h,s,nt,G){for(var i=0;i<G.length;i++){var g=G[i],t=Math.pow(g.t,1.5),y=sea.hz+2+t*h*.3,x=sea.gx+g.o*(8+t*90),a=Math.pow(Math.max(0,Math.sin(s*g.f+g.p)),8);if(a<.03)continue;
  var wd=2+t*12;BX.globalAlpha=a*(nt?.7:.95)*(1-.4*t);BX.fillStyle=nt?"#E6ECFF":"#FFFFFF";BX.fillRect(x-wd/2,y,wd,.7+t*1.3)}BX.globalAlpha=1}

var KC={};
function kPrep(w,h,nt,C){var Z=SZN[SEASON]||SZN.fuyu,key=SEASON+(S3?"3":"")+(nt?"n":"d")+K+w+"x"+h;if(KC[key])return KC[key];var r=rnd(42),i,j;
  /* 12/2 owner「HP最初開いた時にラグい」：前に描いた空の4枚（スマホに覚えさせた物）があれば、描き直さずにそのまま使う */
  if(C){var bm=function(b){var o=lowc(b.width,b.height);o.getContext("2d").drawImage(b,0,0);return o},sky=bm(C.sky),ci=bm(C.ci),far=bm(C.far),near=bm(C.near),SC={far:far,near:near,sea:null}}else{
  var sky=lowc(w*NBD,h*NBD),sx=sky.getContext("2d");sx.scale(NBD,NBD);var g=sx.createLinearGradient(0,0,0,h);(nt?Z.n:Z.d).forEach(function(s){g.addColorStop(s[0],s[1])});sx.fillStyle=g;sx.fillRect(0,0,w,h);
  var hx0=w*.78,hy0=h*.08;
  if(nt){for(i=0;i<w*h/900;i++){var m=Math.pow(r(),3);sx.fillStyle="rgba(225,235,255,"+((.25+m*.7)*(1-.7*r()))+")";sx.beginPath();sx.arc(r()*w,Math.pow(r(),1.4)*h*.6,.25+m*.9,0,6.283);sx.fill()}
    /* 12/19 owner「月2つある」：月のまわりの光（半径60）が大きなぼやけた月に見えた→月と同じ中心に小さく *//* 1/2 スマホの夜は月が長い題の字に重なった → 題の上の、札の右のあいた所に */var mx0=w*(w<700?.92:.87),my0=w<700?91:h*.2,mg=sx.createRadialGradient(mx0,my0,0,mx0,my0,22);mg.addColorStop(0,"rgba(230,236,255,.3)");mg.addColorStop(1,"rgba(230,236,255,0)");sx.fillStyle=mg;sx.fillRect(0,0,w,h*.5);if(!S3){sx.fillStyle="#F2F0E6";sx.beginPath();sx.arc(mx0,my0,8,0,6.283);sx.fill()}else{
      /* オーロラの帯：細い縦の光を、ゆるい波の上に重ねる（緑→上は紫）・冬だけ */
      if(SEASON==="fuyu"){sx.save();sx.globalCompositeOperation="lighter";for(var ax=0;ax<w;ax+=1.5){var u=ax/w,cy=h*(.26+.05*Math.sin(u*5.2+1)+.025*Math.sin(u*13)),st=Math.pow(NZ(u*6,2,3),1.4)*(.45+.55*Math.sin(u*3.1416)),ln=h*(.07+.08*NZ(u*9,7,2));if(st<.05)continue;
        var ag=sx.createLinearGradient(0,cy-ln,0,cy+ln*.35);ag.addColorStop(0,"rgba(150,110,255,0)");ag.addColorStop(.35,"rgba(140,120,255,"+(.16*st)+")");ag.addColorStop(.78,"rgba(90,235,190,"+(.5*st)+")");ag.addColorStop(1,"rgba(90,235,190,0)");sx.fillStyle=ag;sx.fillRect(ax,cy-ln,1.6,ln*1.35)}sx.restore()}
      var mx=w*.8,my=h*.13,mh=sx.createRadialGradient(mx,my,0,mx,my,130);mh.addColorStop(0,"rgba(240,236,220,.38)");mh.addColorStop(.12,"rgba(220,228,255,.16)");mh.addColorStop(1,"rgba(220,228,255,0)");sx.fillStyle=mh;sx.fillRect(0,0,w,h*.6);
      var mm=sx.createRadialGradient(mx-4,my-4,1,mx,my,15);mm.addColorStop(0,"#FFFDF4");mm.addColorStop(1,"#E9E3CF");sx.fillStyle=mm;sx.beginPath();sx.arc(mx,my,15,0,6.283);sx.fill();
      sx.fillStyle="rgba(150,140,120,.18)";[[-5,-3,3.5],[4,4,2.6],[-2,6,1.8],[6,-6,1.6]].forEach(function(c){sx.beginPath();sx.arc(mx+c[0],my+c[1],c[2],0,6.283);sx.fill()});
      /* 今夜の本当の月の形（新月 2000/1/6 18:14 UTC から 29.53日ごと） */var fa=((Date.now()/864e5-10962.76)/29.530588)%1;if(fa<0)fa+=1;var sdx=fa<.5?-(fa/.5)*30:(1-(fa-.5)/.5)*30;
      if(Math.abs(sdx)<29.5){sx.save();sx.beginPath();sx.arc(mx,my,15.5,0,6.283);sx.clip();sx.fillStyle="rgba(8,14,34,.9)";sx.beginPath();sx.arc(mx+sdx,my,16,0,6.283);sx.fill();sx.restore()}}}
  else{var hg=sx.createRadialGradient(hx0,hy0,0,hx0,hy0,w*.75);hg.addColorStop(0,"rgba(255,255,255,.95)");hg.addColorStop(.06,"rgba(255,253,245,.55)");hg.addColorStop(.35,"rgba(255,250,240,.12)");hg.addColorStop(1,"rgba(255,250,240,0)");sx.fillStyle=hg;sx.fillRect(0,0,w,h);
    if(Z.glare){var gg=sx.createRadialGradient(hx0,hy0,0,hx0,hy0,w*.5);gg.addColorStop(0,"rgba(255,255,255,1)");gg.addColorStop(.1,"rgba(255,255,255,.5)");gg.addColorStop(1,"rgba(255,255,255,0)");sx.fillStyle=gg;sx.fillRect(0,0,w,h)}
    if(Z.haze){var hz=sx.createLinearGradient(0,h*.45,0,h*.75);hz.addColorStop(0,"rgba(250,226,234,0)");hz.addColorStop(1,"rgba(250,226,234,.35)");sx.fillStyle=hz;sx.fillRect(0,h*.45,w,h*.3)}}
  if(!KC.ciT){var cw=Math.round(w/3),ch=Math.round(h/3),t=lowc(cw,ch),tx=t.getContext("2d"),im=tx.createImageData(cw,ch);
    for(j=0;j<ch;j++){var v=j/ch,band=Math.exp(-Math.pow((v-.3)/.16,2));if(band<.02)continue;
      for(i=0;i<cw;i++){var u=i/cw,Dn=function(uu){return NZ(uu*2.2+3,v*14,4)*.7+NZ(uu*6.6,v*30,2)*.3},n=Dn(u)*(1-u)+Dn(u-1)*u,al=Math.max(0,n-.5)*2.6*band,k=(j*cw+i)*4;im.data[k]=im.data[k+1]=im.data[k+2]=255;im.data[k+3]=Math.min(255,al*255)}}
    tx.putImageData(im,0,0);KC.ciT=t}
  var ci=lowc(w*2,h),cx=ci.getContext("2d");cx.globalAlpha=(nt?60:Z.cir)/255;cx.drawImage(KC.ciT,0,0,w,h);cx.drawImage(KC.ciT,w-.5,0,w+.5,h);
  var SC=scene(w,h,nt,SEASON,RG[K]||RG.top,K==="top"?.26:0),far=SC.far,near=SC.near}
  if(!KC.sp){var fl=function(c,f){var o=lowc(c.width,c.height),x=o.getContext("2d");x.filter=f;x.drawImage(c,0,0);return o};
    var cr=[0,1,2,3,4].map(function(i){return crystal(101+i*13,64)});
    var crd=cr.map(function(c){var o=lowc(c.width,c.height),x=o.getContext("2d");x.globalAlpha=.35;x.drawImage(c,1,1.4);x.globalAlpha=1;x.filter="brightness(0.82) sepia(.2) hue-rotate(180deg)";x.drawImage(c,0,0);return o});
    var pe=[0,1,2].map(function(i){return petal(7+i,48)}),mo=[0,1,2,3,4].map(function(i){return momiji(31+i*5,56)}),bl=function(a){return a.map(function(c){return fl(c,"blur(4px)")})},dk=function(a){return a.map(function(c){return fl(c,"brightness(.55) saturate(.7)")})};
    KC.sp={cb:bl(cr),pb:bl(pe),mb:bl(mo),c:cr,cd:crd,p:pe,pn:dk(pe),m:mo,mn:dk(mo),ho:glowDot(40,"#CFF27A"),mote:glowDot(20,"#FFF6D8"),sd:softDot(32),sb:fl(softDot(64),"blur(3px)")}}
  var P=[],SZ={sn:[1.1,3.4],c:[3.2,5.5],p:[3,4],m:[4,5],ho:[3.5,4],mote:[1.5,2.5]},VV={f:6,f2:4,sn:14,c:11,p:10,m:12,ho:0,mote:-2.5};
  Z.parts.forEach(function(q){var kd=q[0],per=q[1]*(kd==="f"||kd==="f2"?.8:.55);if(kd==="ho"&&!nt)return;if(kd==="mote"&&nt)return;
    var n=Math.round(w*h/per*.28);/* 12/20 手本N：粒を半分以下に */for(var i=0;i<n;i++){var z=r(),s2=SZ[kd];P.push({x:r()*w,y:kd==="ho"?h*(.5+r()*.35):r()*h,z:z,kind:kd,s:s2?s2[0]+z*s2[1]:.4+z*.9,v:VV[kd]*(.6+z),sp:r()*6.28,ss:(r()-.5)*1.6,ph:r()*6.28,ci:r()*5|0,bl:r()*6.28})}});
  return KC[key]={sky:sky,ci:ci,far:far,near:near,SP:KC.sp,P:P,t:0,sea:SC.sea,G:SC.sea?scGlints(nt?90:160):null}}
/* 傾き・マウスで景色が少しずれる（奥ほど動かない） */
var YK={cx:0,cy:0,tx:0,ty:0,init:0};
/* 12/4 owner「背景さわったら雪が動く・重い・ウザイ」：指・傾き・マウスで空と雪を動かすのをやめた（景色は止まったまま、雪だけ静かに降る） */
var RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
/* 12/2 owner「HPの動作をスムーズに」：指でスクロールしている間は空の粒を止めて、スクロールに力を回す */var box,W0=0,KS=null,raf=0,SCR=0;addEventListener("scroll",function(){SCR=Date.now()},{passive:true});addEventListener("touchmove",function(){SCR=Date.now()},{passive:true});
function paint(){var w=innerWidth,h=Math.min(Math.max(innerHeight*.82,560),760),nt=H.classList.contains("nt");NBD=1;
  if(!box){box=D.createElement("div");box.id="sora";box.setAttribute("aria-hidden","true");D.body.insertBefore(box,D.body.firstChild)}
  box.style.height=h+"px";W0=w;var tok=++PT,ck=SCK(w,h,nt);
  cGet(ck,function(C){if(tok!==PT)return;build(w,h,nt,C,ck)})}
function build(w,h,nt,C,ck){box.innerHTML="";
  var Y=kPrep(w,h,nt,C);function lay(c,css){var d=D.createElement("div");d.className="sol2";c.style.cssText="position:absolute;top:0;height:100%;"+css;d.appendChild(c);box.appendChild(d);return d}
  lay(Y.sky,"left:0;width:100%");var ci=lay(Y.ci,"left:0;width:200%");Y.ci.className="cl";var far=lay(Y.far,"left:-15%;width:130%;top:-5%"),near=lay(Y.near,"left:-15%;width:130%;top:-5%");
  var B=lowc(w*NBD,h*NBD);B.className="sopt";box.appendChild(B);var X=B.getContext("2d");
  KS={w:w,h:h,nt:nt,Y:Y,ci:ci,far:far,near:near,X:X};Y.t=0;
  if(!box.dataset.in){box.dataset.in=1;box.style.opacity=0;requestAnimationFrame(function(){box.style.transition="opacity .45s ease";box.style.opacity=1})}
  if(!C&&!Y.sea)setTimeout(function(){cPut(ck,Y)},1200);
  if(!raf)raf=requestAnimationFrame(tick)}
/* 空の4枚をスマホに覚えさせる（Cache Storage・その日・季節・昼夜・ページの種類・画面の幅ごと。日が変わったら古い物は消す） */
var PT=0,CN="sora-v4",LAYS=["sky","ci","far","near"];
try{window.caches&&caches.delete("sora-v3")}catch(e){}
function SCK(w,h,nt){var d=new Date();return "/__sora/"+d.getFullYear()+"-"+(d.getMonth()+1)+"-"+d.getDate()+"/"+SEASON+(S3?"3":"")+(nt?"n":"d")+"-"+K+"-"+w+"x"+h+"@"+NBD}
function cGet(ck,cb){var done=0,fin=function(C){if(!done){done=1;cb(C)}};if(!window.caches||!window.createImageBitmap)return fin(null);setTimeout(function(){fin(null)},700);
  try{caches.open(CN).then(function(c){return Promise.all(LAYS.map(function(n){return c.match(ck+"/"+n)}))}).then(function(R){if(R.some(function(x){return !x}))return null;
    return Promise.all(R.map(function(x){return x.blob()})).then(function(B){return Promise.all(B.map(function(b){return createImageBitmap(b)}))}).then(function(I){var C={};LAYS.forEach(function(n,i){C[n]=I[i]});return C})}).then(fin,function(){fin(null)})}catch(e){fin(null)}}
function cPut(ck,Y){if(!window.caches||!Y.sky.toBlob)return;try{caches.open(CN).then(function(c){
  c.keys().then(function(ks){var day=ck.split("/")[2];ks.forEach(function(q){if(/\/__sora\/\d{4}-/.test(q.url)&&q.url.indexOf("/__sora/"+day+"/")<0)c.delete(q)})});
  LAYS.forEach(function(n){Y[n].toBlob(function(b){if(b)c.put(ck+"/"+n,new Response(b,{headers:{"Content-Type":"image/png"}}))},"image/png")})}).catch(function(){})}catch(e){}}
function tick(){raf=0;if(!KS||KS.done)return;KS.done=1;frame()}
/* 12/20 23:50 owner「HP重い・タッチと動作がラグい」：CPU4倍で測ると、空の粒を JS で1秒30回描き直すのと景色の3枚へ毎コマ同じ transform を書くので
   メインの処理の約9割が埋まり、指で押してから反応まで100ms超え（動きを止めると idle 97%・反応半分）。
   → 粒は最初に1回だけ奥・手前の2枚の絵に描き（上下につなげた2段）、落ちる・揺れる・瞬くはブラウザの合成（CSS の transform/opacity）に任せる。JS は毎コマ何もしない */
function frame(){var w=KS.w,h=KS.h,nt=KS.nt,Y=KS.Y,SP=Y.SP,BX=KS.X;
  BX.setTransform(NBD,0,0,NBD,0,0);BX.clearRect(0,0,w,h);if(Y.sea){BX.save();BX.translate(0,-h*.05);scGlint(BX,Y.sea,w,h,1.7,nt,Y.G);BX.restore()}
  if(!D.getElementById("sofxcss")){var st=D.createElement("style");st.id="sofxcss";st.textContent="#sora .sofx{position:absolute;left:0;top:0;width:100%;will-change:transform}#sora .sofx>canvas{height:100%}@keyframes sofall{from{transform:translate3d(0,-50%,0)}to{transform:translate3d(0,0,0)}}@keyframes sorise{from{transform:translate3d(0,0,0)}to{transform:translate3d(0,-50%,0)}}@keyframes sosw{from{transform:translate3d(-5px,0,0)}to{transform:translate3d(5px,0,0)}}@keyframes soho{from{opacity:.25}to{opacity:1}}@media (prefers-reduced-motion:reduce){#sora .sofx{animation:none!important}}";D.head.appendChild(st)}
  var G={};Y.P.forEach(function(p){var g=p.kind==="ho"?"ho":p.v<0?"up":p.z<.5?"far":"near";(G[g]=G[g]||[]).push(p)});
  Object.keys(G).forEach(function(g){var two=g!=="ho",cv=lowc(w*NBD,h*NBD*(two?2:1)),x=cv.getContext("2d"),vs=0;
    G[g].forEach(function(p){vs+=Math.abs(p.v);[0,-h,h].forEach(function(dy){var yy=p.y+dy;if(yy<-30||yy>h+30)return;pdraw(x,p,p.x,yy,nt,SP);if(two)pdraw(x,p,p.x,yy+h,nt,SP)})});
    var sw=D.createElement("div");sw.className="sofx";sw.style.height=(two?h*2:h)+"px";var fa=D.createElement("div");fa.className="sofx";fa.style.height="100%";fa.appendChild(cv);sw.appendChild(fa);
    var v=Math.max(3,vs/G[g].length);
    if(g==="ho")fa.style.animation="soho 3.6s ease-in-out infinite alternate";
    else{fa.style.animation=(g==="up"?"sorise ":"sofall ")+(h/v).toFixed(1)+"s linear infinite";sw.style.animation="sosw "+(g==="far"?9:6.5)+"s ease-in-out infinite alternate"}
    KS.X.canvas.parentNode.insertBefore(sw,KS.X.canvas)})}
function pdraw(BX,p,X,Yy,nt,SP){var k=p.kind;BX.setTransform(NBD,0,0,NBD,0,0);
    if(k==="sn"){var nr2=p.z>.93,S3=nr2?p.s*3.2:p.s;BX.globalAlpha=nr2?(nt?.12:.28):(nt?.45+p.z*.4:.6+p.z*.4);BX.drawImage(nr2?SP.sb:SP.sd,X-S3,Yy-S3,S3*2,S3*2)}
    else if(k==="f"||k==="f2"){BX.globalAlpha=k==="f2"?(nt?.15+p.z*.25:.35+p.z*.35):(nt?.35+p.z*.5:.55+p.z*.45);var r=p.s*(k==="f2"?.7:1)*1.6;BX.drawImage(SP.sd,X-r,Yy-r,r*2,r*2)}
    else if(k==="ho"){BX.globalAlpha=.4+.6*Math.abs(Math.sin(p.bl));BX.drawImage(SP.ho,X-p.s*2,Yy-p.s*2,p.s*4,p.s*4)}
    else if(k==="mote"){BX.globalAlpha=.35+.35*Math.sin(p.bl);BX.drawImage(SP.mote,X-p.s,Yy-p.s,p.s*2,p.s*2)}
    else{var tilt=Math.cos(p.sp*.8),sy=.3+.7*Math.abs(tilt),rot=p.sp*(k==="c"?.3:.6),cs=Math.cos(rot),sn=Math.sin(rot),nr=p.z>.88;
      var img=nr?(k==="c"?SP.cb[p.ci]:k==="p"?SP.pb[p.ci%3]:SP.mb[p.ci]):k==="c"?(nt?SP.c[p.ci]:SP.cd[p.ci]):k==="p"?(nt?SP.pn:SP.p)[p.ci%3]:(nt?SP.mn:SP.m)[p.ci];
      BX.globalAlpha=nr?(nt?.35:.55):(nt?(k==="c"?.7:.8):.92)*(.6+.4*p.z)+(k==="c"&&!nt?Math.pow(Math.abs(tilt),12)*.4:0);
      var S2=nr?p.s*1.9:p.s;BX.setTransform(NBD*cs,NBD*sn,-NBD*sn*sy,NBD*cs*sy,NBD*X,NBD*Yy);BX.drawImage(img,-S2,-S2,S2*2,S2*2)}
  BX.setTransform(NBD,0,0,NBD,0,0);BX.globalAlpha=1}

/* ---- 表紙：4冊のノートの扉（見本 v3 と同じ形）。中身は毎朝の本物（開催中の数と写真・街の数・品物の数・これから開く店の数） ---- */
var DOOR={
 ie:{st:[[0,'#0B1B47'],[.45,'#24478F'],[.75,'#5E7FC4'],[.92,'#B98A86'],[1,'#D9A07E']],sun:[.5,1.1,'#FFC98A',.5],cl:['#9FB4E6','#E7B49A','#1C2E66'],cov:.6,band:[.15,.6],haze:'#F0B98E'},
 ka:{st:[[0,'#0C3D33'],[.45,'#1B6A57'],[.8,'#4E9A73'],[1,'#8CC08A']],sun:[.86,0,'#FFF6C0',1],cl:['#E9F7DA','#CFE8B2','#2B5E4E'],cov:.72,band:[0,.4],rays:1,haze:'#7FB487'},
 kt:{st:[[0,'#1E1650'],[.4,'#4B358F'],[.7,'#8E5DA6'],[.88,'#B9779E'],[1,'#D48E8E']],sun:[.78,1.06,'#FFC4A8',.8],cl:['#F2B9D0','#D58DB3','#3A2A70'],cov:.5,band:[.25,.75],haze:'#C9868F'}
};
function doorSky(c){var r=c.getBoundingClientRect(),W=r.width,H=r.height,s=c.getAttribute("data-s"),P=DOOR[s];if(!W)return;var x=size(c,W,H,Math.min(devicePixelRatio||1,2));
  var g=x.createLinearGradient(0,0,0,H);P.st.forEach(function(z){g.addColorStop(z[0],z[1])});x.fillStyle=g;x.fillRect(0,0,W,H);bloom(x,W,H,P.sun,1);if(P.rays)rays(x,W,H,P.sun);
  x.drawImage(clouds(P,W,H,{ie:2.2,ka:6.6,kt:4.4}[s]),0,0,W,H);bloom(x,W,H,P.sun,.45);var hz=x.createLinearGradient(0,H*.8,0,H);hz.addColorStop(0,rgba(P.haze,0));hz.addColorStop(1,rgba(P.haze,.75));x.fillStyle=hz;x.fillRect(0,0,W,H);
  var sd=11;function rnd(){sd=(sd*9301+49297)%233280;return sd/233280}
  if(s==="ie"){[[.2,'#2A3A72',.6],[.35,'#18234F',.85],[.5,'#0B1236',1]].forEach(function(L){var bx=-10;while(bx<W){var bw=8+rnd()*22,bh=H*(.06+rnd()*L[0]*.55),top=H-bh-(1-L[2])*H*.12;x.fillStyle=L[1];x.fillRect(bx,top,bw,bh+H);
      for(var yy=top+3;yy<H;yy+=5)for(var xx=bx+2;xx<bx+bw-2;xx+=4)if(rnd()<.22*L[2]){var w2=rnd();x.fillStyle="rgba(255,"+(190+w2*50|0)+","+(120+w2*70|0)+","+((.3+rnd()*.6)*L[2])+")";x.fillRect(xx,yy,1.6,1.6)}bx+=bw+rnd()*3}});
    var cg=x.createRadialGradient(W*.5,H,0,W*.5,H,W*.7);cg.addColorStop(0,"rgba(255,190,120,.25)");cg.addColorStop(1,"rgba(255,190,120,0)");x.fillStyle=cg;x.fillRect(0,0,W,H)}
  else if(s==="ka"){/* 12/2 owner「最初開いた時ラグい」：葉の影26個を1枚に描いてから1回だけぼかす（前は26回ぼかしていた） */var lf=lowc(W,H),lx=lf.getContext("2d");for(var i=0;i<26;i++){var px=rnd()*W*.6,py=rnd()*H*.5,rr=14+rnd()*34;lx.save();lx.translate(px,py);lx.rotate(rnd()*6);lx.scale(1,.45);lx.fillStyle="rgba(8,40,30,"+(.08+rnd()*.12)+")";lx.beginPath();lx.arc(0,0,rr,0,7);lx.fill();lx.restore()}x.save();x.filter="blur(7px)";x.drawImage(lf,0,0,W,H);x.restore();
    for(i=0;i<14;i++){px=W*.45+rnd()*W*.55;py=rnd()*H*.8;rr=.5+rnd()*1.1;var mg=x.createRadialGradient(px,py,0,px,py,rr*4);mg.addColorStop(0,"rgba(255,252,220,.85)");mg.addColorStop(1,"rgba(255,252,220,0)");x.fillStyle=mg;x.beginPath();x.arc(px,py,rr*4,0,7);x.fill()}}
  else{var cx=W*.78,tp=H*.2,gw=52,gh=H*.66,gg=x.createLinearGradient(0,tp,0,tp+gh);gg.addColorStop(0,"rgba(255,236,226,.15)");gg.addColorStop(1,"rgba(255,236,226,.85)");x.save();x.globalCompositeOperation="screen";
    var sp=x.createRadialGradient(cx,tp+gh,0,cx,tp+gh,W*.6);sp.addColorStop(0,"rgba(255,214,200,.6)");sp.addColorStop(1,"rgba(255,214,200,0)");x.fillStyle=sp;x.fillRect(0,0,W,H);
    x.shadowColor="rgba(255,214,226,.95)";x.shadowBlur=34;x.fillStyle=gg;x.beginPath();x.moveTo(cx-gw/2,tp+gw/2);x.arc(cx,tp+gw/2,gw/2,Math.PI,0);x.lineTo(cx+gw/2,tp+gh);x.lineTo(cx-gw/2,tp+gh);x.fill();x.shadowBlur=0;
    x.fillStyle="rgba(255,226,214,.25)";x.beginPath();x.moveTo(cx-gw/2,tp+gh);x.lineTo(cx+gw/2,tp+gh);x.lineTo(cx+gw*2.2,H);x.lineTo(cx-gw*2.2,H);x.fill();x.restore();
    for(i=0;i<36;i++){x.fillStyle="rgba(255,235,245,"+(.25+rnd()*.6)+")";x.beginPath();x.arc(cx-90+rnd()*180,tp+rnd()*(H-tp),.4+rnd()*1.4,0,7);x.fill()}}}
/* 扉の空も一度描いたらスマホに覚えさせる（毎回描くと開いた時に約1秒止まっていた） */
function doorSkyC(c){var r=c.getBoundingClientRect(),W=r.width,H=r.height,dp=Math.min(devicePixelRatio||1,2);if(!W)return;var ck="/__sora/door-v2/"+c.getAttribute("data-s")+"-"+Math.round(W)+"x"+Math.round(H)+"@"+dp;
  cOne(ck,function(b){if(b){var x=size(c,W,H,dp);x.drawImage(b,0,0,W,H)}else{doorSky(c);setTimeout(function(){if(c.toBlob&&window.caches)c.toBlob(function(bl){if(bl)caches.open(CN).then(function(q){q.put(ck,new Response(bl,{headers:{"Content-Type":"image/png"}}))}).catch(function(){})},"image/png")},900)}})}
function cOne(ck,cb){var done=0,fin=function(v){if(!done){done=1;cb(v)}};if(!window.caches||!window.createImageBitmap)return fin(null);setTimeout(function(){fin(null)},500);
  try{caches.open(CN).then(function(c){return c.match(ck)}).then(function(r){return r?r.blob().then(function(b){return createImageBitmap(b)}):null}).then(fin,function(){fin(null)})}catch(e){fin(null)}}
/* 12/6 1件ページの下「この近くで、ほかに」：開店のページには近くのおでかけ、おでかけのページには近くの新しいお店（/shin/mine.json の w）。街ならワンタップで「わたしの街」に */
function near(){var p=location.pathname.replace(/\.html$/,""),m=/^\/(o|kaiten)\/[\w-]+$/.exec(p);if(!m||D.querySelector(".nrx"))return;
 fetch("/shin/mine.json").then(function(r){return r.json()}).then(function(J){var key=J.w&&J.w[p];if(!key)return;
  var E=function(z){return String(z||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})},AR='<svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg>';
  var cm=/^(.+?市)(.+区)$/.exec(key),pf=key.charAt(0)==="@"?key.slice(1):null,t=null;J.tw.forEach(function(x){if(x[0]===key)t=x});if(!pf&&t)pf=t[1];
  function pick(k,cap){var L=[],u={},sc="";[key,cm&&cm[1],pf&&"@"+pf].forEach(function(q,i){if(!q||L.length>=cap||(i===2&&L.length))return;/* 12/22 UIUX C-2：川西の「この近く」に加古川・神河（同じ県の遠い街）が混ざっていた → 府県ぜんたいは近くに1件も無い時だけ・その時は題も「兵庫の」 */((J.d[q]||{})[k]||[]).forEach(function(x){var nk=x[0].replace(/[\s　]|20\d\d/g,"");if(L.length<cap&&!u[nk]&&x[1]!==p&&!L.some(function(y){var yk=y[0].replace(/[\s　]|20\d\d/g,"");return yk.indexOf(nk)===0||nk.indexOf(yk)===0})){u[nk]=1;L.push(x);if(i&&!sc)sc=i===1?cm[1]:pf+"ぜんたい"}})});return{L:L,sc:sc}}
  var nonpf=0;function sec(k,ttl,cap,col){var r=pick(k,cap);if(!r.L.length)return"";if(pf&&r.sc===pf+"ぜんたい"){ttl=ttl.replace("この近くの",pf+"の");r.sc=""}else{nonpf=1;if(r.sc&&ttl.indexOf("この近くの")===0){ttl=ttl.replace("この近くの",E(r.sc)+"の");r.sc=""}}return '<div class="sms" style="--a:'+col+'"><p class="smt"><i></i>'+ttl+(r.sc?'<small>'+E(r.sc)+'もふくむ</small>':'')+'</p>'+r.L.map(function(x){return '<a class="smr" href="'+E(x[1])+'"><span><b>'+E(x[0])+'</b><small>'+E(x[2])+'</small></span>'+AR+'</a>'}).join("")+'</div>'}
  var nm=key.charAt(0)==="@"?key.slice(1):key,h=m[1]==="kaiten"?sec("o","この近くの今週のおでかけ",3,COL.od[0])+sec("k","この近くのほかの新しいお店",3,COL.kt[0]):sec("k","この近くのもうすぐ開くお店",3,COL.kt[0])+sec("o","この近くのほかのおでかけ",2,COL.od[0]);
  if(!h)return;var me=null;try{me=JSON.parse(localStorage.getItem("tn_mine")||"null")}catch(e){}
  var B=D.createElement("section");B.className="smn nrx";B.innerHTML='<div class="smh"><span class="son"><i style="--a:'+COL.ie[0]+'"></i>NEARBY</span></div><h2 class="smn1">'+E(nonpf||!pf?nm+"の近くで":pf+"で")+'、ほかに</h2>'+h+(t&&!(me&&me[0]===t[0])?'<button type="button" class="smb nrb">'+E(t[0])+'を「わたしの街」にする</button><p class="svp">トップに、この街の新しいお店とおでかけが毎日出ます。</p>':'');
  var hh=D.querySelector("h1"),host=(hh&&hh.closest(".wrap"))||D.getElementById("main")||D.body;host.appendChild(B);
  var nb=B.querySelector(".nrb");if(nb)nb.onclick=function(){try{localStorage.setItem("tn_mine",JSON.stringify([t[0],t[1]]))}catch(e){}nb.outerHTML='<p class="svp">「わたしの街」にしました。トップに出ます。</p>'}}).catch(function(){})}
/* 12/6 保存したもの：1件ページ（/o/・/kaiten/）の「保存」→ トップに 近い日順で「あしたから・あしたまで・あした開店」（この端末だけ・tn_saved） */
function svGet(){try{return JSON.parse(localStorage.getItem("tn_saved")||"[]")}catch(e){return[]}}
function svPut(L){try{localStorage.setItem("tn_saved",JSON.stringify(L.slice(-80)))}catch(e){}}
function savebtn(){var p=location.pathname.replace(/\.html$/,""),m=/^\/(o|kaiten)\/([\w-]+)$/.exec(p),h=D.querySelector("h1");if(!m||!h||D.querySelector(".svb")||/見つかりません/.test(h.textContent))return;
 var it={u:p,t:((h.firstChild&&h.firstChild.nodeType===3?h.firstChild.textContent:h.textContent)||"").replace(/\s*(\d{4}\s*)?日程・場所.*$/,"").trim().slice(0,60),k:m[1]==="o"?"o":"k"};
 /* 12/25 日が変わった店はアドレスの日付が古いまま → ページに出ている日を使う。日が未発表の店は「2027年1月下旬」のまま覚える（1日と決めつけない）・閉まる店は「閉店」 */
 if(it.k==="k"){var w=/^kan-|^kouji$/.test(m[2])?null/* 館のまとめ・工事の一覧は1つの日が無い */:D.querySelector(".sp-when[data-d]"),wb=w&&w.querySelector("b"),wt=wb&&wb.firstChild?wb.firstChild.textContent.trim():"",dd=w?w.dataset.d:"";if(w&&w.dataset.k==="close")it.c=1;
  if(/^kouji-/.test(m[2]))it.z="早くて "+(wt||"日は未発表")/* 役所の書類の「いちばん早い日」。開店日ではない */;else if(dd&&/\d\/\d/.test(wt))it.s=it.e=dd;else if(dd){it.z=wt.replace(/^\d{4}年/,"");it.e=new Date(Date.UTC(+dd.slice(0,4),+dd.slice(5,7),0)).toISOString().slice(0,10)}}
 else[].some.call(D.querySelectorAll('script[type="application/ld+json"]'),function(sc){try{var j=JSON.parse(sc.textContent),g=j["@graph"]||[j];return g.some(function(x){if(x["@type"]==="Event"&&x.startDate){it.s=x.startDate.slice(0,10);it.e=(x.endDate||x.startDate).slice(0,10);return true}})}catch(e){}});
 var b=D.createElement("button");b.type="button";b.className="svb";
 function on(){return svGet().some(function(x){return x.u===p})}
 function draw(){var o=on();b.classList.toggle("on",o);b.setAttribute("aria-pressed",o);b.innerHTML='<svg viewBox="0 0 24 24"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg><span>'+(o?"保存しました（トップに出ます）":"保存する")+'</span>'}
 b.onclick=function(){var L=svGet().filter(function(x){return x.u!==p});if(!on())L.push(it);svPut(L);draw()};draw();
 /* 12/6 カレンダーに入れる：7日までの催しは期間ごと・長い催しは最終日に「きょうまで」・お店は開店の日 */
 var W=D.createElement("span");W.className="svw";W.appendChild(b);
 if(it.s&&it.e&&it.e>=new Date().toISOString().slice(0,10)){var ds=function(x){return x.replace(/-/g,"")},nx=function(x){var d=new Date(x+"T00:00:00");d.setDate(d.getDate()+1);return d.getFullYear()+("0"+(d.getMonth()+1)).slice(-2)+("0"+d.getDate()).slice(-2)},
  long=(new Date(it.e)-new Date(it.s))/864e5>7,s0=long?it.e:it.s,tt=it.t+(it.k==="k"?(/閉店/.test(D.title)?" 最終営業日":/営業再開|リニューアル|新装/.test(D.title)?" リニューアル":/期間限定/.test(D.title)?" 初日（期間限定）":" 開店"):long?"（最終日）":""),
  url=location.origin+p,gq="https://calendar.google.com/calendar/render?action=TEMPLATE&text="+encodeURIComponent(tt)+"&dates="+ds(s0)+"/"+nx(it.e)+"&details="+encodeURIComponent(url);
  var ics=["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//note//cal//JA","BEGIN:VEVENT","UID:"+p.replace(/\W/g,"")+"@note","DTSTAMP:"+new Date().toISOString().replace(/[-:]/g,"").slice(0,15)+"Z","DTSTART;VALUE=DATE:"+ds(s0),"DTEND;VALUE=DATE:"+nx(it.e),"SUMMARY:"+tt.replace(/[,;]/g," "),"DESCRIPTION:"+url,"URL:"+url,"BEGIN:VALARM","TRIGGER:-PT15H","ACTION:DISPLAY","DESCRIPTION:"+tt.replace(/[,;]/g," "),"END:VALARM","END:VEVENT","END:VCALENDAR"].join("\r\n");
  var c=D.createElement("details");c.className="svc";c.innerHTML='<summary><svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="3"/><path d="M4 10h16M9 3v4M15 3v4"/></svg><span>カレンダーに入れる</span></summary><div><a href="'+gq+'" target="_blank" rel="noopener" data-k="カレンダー｜Google">Googleカレンダー</a><a href="data:text/calendar;charset=utf-8,'+encodeURIComponent(ics)+'" download="'+p.split("/").pop()+'.ics" data-k="カレンダー｜iPhone">iPhone・そのほか</a><small>'+(long?"長い催しなので、最終日に入ります。":"")+"「iPhone・そのほか」で入れると、前の日の夕方にお知らせが出ます。"/* 12/22 UIUX C-2：Google のリンクはお知らせを決められないのに、両方に出ると書いていた */+'</small></div>';c.addEventListener("toggle",function(){/* 12/14 夜の UI/UX 調べ：開いた直後、Google・iPhone のリンクが下の固定ナビに隠れて押せなかった → ナビより上まで送る */if(c.open)try{var dv=c.querySelector("div"),r=dv.getBoundingClientRect(),lim=innerHeight-110;if(r.bottom>lim)scrollBy({top:r.bottom-lim,behavior:"smooth"})}catch(e){}if(c.open)try{window.SHIN_COUNT&&window.SHIN_COUNT("クリック：カレンダー｜開いた")}catch(e){}});W.appendChild(c);/* 12/11 上にこのボタンがある時、下の「◯◯までをカレンダーに入れる」（30日で押し0）は二重なので外す */setTimeout(function(){[].forEach.call(D.querySelectorAll(".oact a"),function(a){if(/カレンダーに入れる/.test(a.textContent))a.remove()})},0)}
 h.insertAdjacentElement("afterend",W)}
/* 12/6 22:03 owner「もっと本気で俺たちだけのHP」：山すその「街の灯」＝今週の本物の開店とおでかけ。灯1つ＝1つの街（大きさ＝件数・左右＝地図の東西・高さ＝南北）。押すとその街の中身 */
function lights(){if(!S3||K!=="top"||D.querySelector(".stl"))return;var sq=D.querySelector(".sq"),qq=D.querySelector(".soq");if(!sq)return;
  fetch("/shin/mine.json").then(function(r){return r.json()}).then(function(J){var T={},A=[];J.tw.forEach(function(t){if(t[4])T[t[0]]=t});
    Object.keys(J.d).forEach(function(k){if(k[0]==="@")return;var v=J.d[k],n=(v.o||[]).length+(v.k||[]).length+(v.c||[]).length;if(!n)return;var t=T[k],xy=t&&t[4];
      if(!xy){var ps=J.tw.filter(function(q){return q[4]&&q[0].indexOf(k)===0});if(!ps.length)return;xy=[0,0];ps.forEach(function(q){xy[0]+=q[4][0]/ps.length;xy[1]+=q[4][1]/ps.length})}
      A.push({k:k,p:t?t[1]:"",n:n,x:xy[0],y:xy[1],v:v})});if(!A.length)return;
    var x0=Math.min.apply(null,A.map(function(a){return a.x})),x1=Math.max.apply(null,A.map(function(a){return a.x})),y0=Math.min.apply(null,A.map(function(a){return a.y})),y1=Math.max.apply(null,A.map(function(a){return a.y}));
    var L=D.createElement("div");L.className="stl";if(qq){var rn=qq.textContent.indexOf("関東")>=0?"関東":"関西",tot0=0;A.forEach(function(a){tot0+=a.n});qq.innerHTML="今週の"+rn+"に、<br>灯りが"+A.length+"。";var c=D.createElement("p");c.className="soc";c.textContent="灯り1つ＝今週お店が開くか、おでかけがある街。押すと中身が見られます（全部で"+tot0+"件）";qq.after(c)}var top=sq.getBoundingClientRect().top+scrollY,w=innerWidth,bw=Math.min(w,1100),bx=(w-bw)/2;L.style.top=(top-140)+"px";L.style.height="132px";
    var tot=0;A.forEach(function(a){tot+=a.n;var b=D.createElement("button");b.type="button";b.className="stb";var u=(a.x-x0)/((x1-x0)||1),v=(a.y-y0)/((y1-y0)||1),sz=4+Math.min(7,Math.sqrt(a.n)*2)*(.6+v*.5);
      b.style.left=(bx+18+u*(bw-36))+"px";b.style.top=(12+v*104)+"px";b.style.setProperty("--s",sz+"px");b.style.animationDelay=(-Math.random()*4).toFixed(2)+"s";b.setAttribute("aria-label",a.k+" 今週"+a.n+"件");b.onclick=function(e){e.stopPropagation();pop(a,b)};L.appendChild(b)});
    D.body.appendChild(L);
    D.addEventListener("click",function(){var o=D.querySelector(".stp");if(o)o.remove()})}).catch(function(){})
  function pop(a,b){var o=D.querySelector(".stp");if(o)o.remove();o=D.createElement("div");o.className="stp";var E=function(t){return String(t).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
    var rows=[].concat((a.v.k||[]).map(function(r){return ["開く",r]}),(a.v.o||[]).map(function(r){return ["おでかけ",r]}),(a.v.c||[]).map(function(r){return ["閉まる",r]})).slice(0,4);
    o.innerHTML='<b>'+E(a.k)+'</b><small>今週 '+a.n+'件</small>'+rows.map(function(r){return '<a href="'+E(r[1][1])+'"><i>'+r[0]+'</i>'+E(r[1][0])+'</a>'}).join("")+'<button type="button" class="stm">この街を「わたしの街」にする</button>';
    o.onclick=function(e){e.stopPropagation()};o.querySelector(".stm").onclick=function(){try{localStorage.setItem("tn_mine",JSON.stringify([a.k,a.p]))}catch(e){}location.reload()};
    var r=b.getBoundingClientRect(),L=b.parentNode;o.style.top=(parseFloat(b.style.top)+18)+"px";o.style.left=Math.max(12,Math.min(innerWidth-272,r.left-120))+"px";L.appendChild(o)}}
function saved(){var M=D.querySelector(".sodr");if(!M)return;var T=new Date(),f=function(d){return d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2)},td=f(T),tm=f(new Date(T.getTime()+864e5));
 var L=svGet().filter(function(x){return !x.e||x.e>=td});if(!L.length)return;L.sort(function(a,b){return(a.s&&a.s>td?a.s:td).localeCompare(b.s&&b.s>td?b.s:td)||(a.e||"").localeCompare(b.e||"")});
 function md(s){return +s.slice(5,7)+"/"+(+s.slice(8,10))}
 function tag(x){if(x.k==="k"){var kw=x.c?"閉店":"開店";return x.z?[x.z+" "+kw,0]:!x.s?["店のまとめ",0]:x.s===td?["きょう"+kw,1]:x.s===tm?["あした"+kw,1]:x.s>td?[md(x.s)+" "+kw,0]:[kw+"しました",0]}
  if(x.s&&x.s===x.e&&x.s>=td)return x.s===td?["きょうだけ",1]:x.s===tm?["あしただけ",1]:[md(x.s)+"だけ",0];if(x.s&&x.s===tm)return["あしたから",1];if(x.e===td)return["きょうまで",1];if(x.e===tm)return["あしたまで",1];if(x.s&&x.s>td)return[md(x.s)+"から",0];return[x.e?md(x.e)+"まで":"開催中",0]}
 var E=function(z){return String(z||"").replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})};
 var h='<div class="smh"><span class="son"><i style="--a:#E0457B"></i>SAVED</span><span class="svn">'+L.length+'件</span></div><h2 class="smn1">保存したもの</h2>'+L.slice(0,6).map(function(x){var g=tag(x);return '<a class="smr" href="'+E(x.u)+'"><span><b>'+E(x.t)+'</b><small>'+(x.k==="k"?"お店":"おでかけ")+'</small></span><em class="svt'+(g[1]?" hot":"")+'">'+g[0]+'</em></a>'}).join("")+'<p class="svp">この端末だけに残ります。前の日になると「あしたから」と出ます。</p>';
 var B=D.createElement("div");B.className="smn svd";B.innerHTML=h;var mn=D.getElementById("smn");mn?mn.insertAdjacentElement("afterend",B):M.appendChild(B)}
/* 12/6 まとめて検索：店・おでかけ・街・年末年始のごみを1つの箱で（/shin/q.json は押した時だけ読む） */
/* 12/13 夜（Astra）P1：データは朝に作るので、日付が変わると前の日の店が「これから開く」「きょう開店」のまま出ていた → 日本時間のきょうと比べて言い方を直す */
function mdCmp(t){var m=String(t||"").match(/(\d{1,2})\/(\d{1,2})/);if(!m)return null;var n=new Date(Date.now()+9*36e5),y=n.getUTCFullYear(),M=+m[1],Dd=+m[2],tm=n.getUTCMonth()+1;if(M<tm-6)y++;else if(M>tm+6)y--;var a=y*1e4+M*100+Dd,b=n.getUTCFullYear()*1e4+tm*100+n.getUTCDate();return a<b?-1:a>b?1:0}
function ktFix(t){t=String(t||"");if(!/^(これから開く|きょう開店|きょう開く)/.test(t))return t;var c=mdCmp(t);if(c===null)return t;return t.replace(/^(これから開く|きょう開店|きょう開く)/,c<0?"開いた":c===0?"きょう開く":"これから開く")}
window.__ktFix=ktFix;window.__mdCmp=mdCmp;
function qbox(){var W=D.getElementById("sq");if(!W)return;var I=W.querySelector("input"),R=W.querySelector(".sqr"),Q=null,ld=0,tm=0;
 var KN={k:["お店",COL.kt[0]],o:["おでかけ",COL.od[0]],m:["街の家と土地",COL.ie[0]],g:["年末年始のごみ",COL.ka[0]]};
 function E(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
 function nz(x){x=String(x||"");try{x=x.normalize("NFKC")}catch(e){}return x.toLowerCase().replace(/[ァ-ヶ]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96)}).replace(/[\s・　]/g,"")}
 function load(f){if(Q)return f();if(ld)return;ld=1;R.hidden=false;R.innerHTML='<p class="sqm">読み込み中…</p>';fetch("/shin/q.json").then(function(r){return r.json()}).then(function(j){Q=j.q.map(function(x){return x.concat([nz(x[1]+" "+x[2]+" "+x[4])])});f()}).catch(function(){ld=0;R.innerHTML='<p class="sqm">いま読み込めませんでした。</p>'})}
 /* 12/20 19時 手本C：言いかえ（USJ で0件・関東「ディズニー」で0件）→ 別名も同じに探す・0件の時は近い候補を出す */
 var AL0={"usj":["ユニバーサル","ユニバ"],"ユニバ":["ユニバーサル","ユニバ"],"ユニバーサルスタジオ":["ユニバーサル"],"ディズニー":["ディズニー","舞浜","浦安"],"ディズニーランド":["ディズニー","舞浜"],"ディズニーシー":["ディズニー","舞浜"],"tdl":["ディズニー","舞浜"],"tds":["ディズニー","舞浜"],"tdr":["ディズニー","舞浜","浦安"],"みなとみらい":["みなとみらい","mm"],"mm":["みなとみらい","mm21"],"mm21":["みなとみらい","mm21"],"ひらパー":["ひらかたパーク","ひらパー"],"海遊館":["海遊館","天保山"],"スカイツリー":["スカイツリー","押上"],"お台場":["お台場","台場"],"梅田":["梅田","大阪駅"],"なんば":["なんば","難波"],"難波":["なんば","難波"]},AL={};for(var ak in AL0)AL[nz(ak)]=AL0[ak].map(nz);
 function hit(x,t){if(x[5].indexOf(t)>=0)return true;var a=AL[t];return !!(a&&a.some(function(y){return x[5].indexOf(y)>=0}))}
 /* 12/23 夜の指摘 C-1：「30+」と出るのに残りへ行けなかった → 種類ごとに「ぜんぶ見る」。店は開く日の近い順（日が未発表は後ろ・開いた店は最後）。候補から開いて戻ると検索が消えていた → 戻った時だけ元に戻す */
 var op={},lw="";
 function kd(x){var t=ktFix(x[2]),m=t.match(/(\d{1,2})\/(\d{1,2})/),d=0;if(m){var n=new Date(Date.now()+9*36e5),y=n.getUTCFullYear(),M=+m[1],tm0=n.getUTCMonth()+1;if(M<tm0-6)y++;else if(M>tm0+6)y--;d=y*1e4+M*100+ +m[2]}
  return /^きょう/.test(t)?0:/^開いた/.test(t)?3e8-d:d?d:1e8}
 R.addEventListener("click",function(e){var b=e.target.closest(".sqm2");if(b){op[b.dataset.k]=1;var y=R.scrollTop;run();R.scrollTop=y;return}if(e.target.closest("a"))try{sessionStorage.setItem("tn_q",JSON.stringify([I.value,op,R.scrollTop]))}catch(x){}});
 try{var bk=JSON.parse(sessionStorage.getItem("tn_q")||"null"),nv=performance.getEntriesByType("navigation")[0];sessionStorage.removeItem("tn_q");if(bk&&nv&&nv.type==="back_forward"){I.value=bk[0];lw=nz(bk[0]);op=bk[1]||{};load(function(){run();R.scrollTop=bk[2]||0})}}catch(x){}
 function run(){var w=nz(I.value);if(w!==lw){op={};lw=w}if(!w){R.hidden=true;R.innerHTML="";return}var ws=I.value.trim().split(/[\s　]+/).map(nz).filter(Boolean),G={k:[],o:[],m:[],g:[]};
  Q.forEach(function(x){if(ws.every(function(t){return hit(x,t)})){var L=G[x[0]];if(L)L.push(x)}});if(!/ごみ|年末|年始|収集|役所|粗大/.test(w))G.g=[];/* 12/23 街の名前で探した時にごみの収集が10件並んでいた → ごみ・役所の言葉で探した時だけ出す */
  var nn=0;for(var gk in G)nn+=G[gk].length;if(!nn&&w.length>=2){var bg=[];for(var bi=0;bi<w.length-1;bi++)bg.push(w.substr(bi,2));var sc=[];Q.forEach(function(x){var c=0;bg.forEach(function(g){if(x[5].indexOf(g)>=0)c++});if(c>=Math.max(1,Math.ceil(bg.length*.5)))sc.push([c,x])});sc.sort(function(a,b){return b[0]-a[0]});if(sc.length){var nh='<p class="sqm">「'+E(I.value)+'」はありませんでした。近い候補：</p>'+sc.slice(0,6).map(function(z){var x=z[1];return '<a class="sqi" href="'+E(x[3])+'"><b>'+E(x[1])+'</b><small>'+E(x[0]==="k"?ktFix(x[2]):x[2])+'</small></a>'}).join("");R.hidden=false;R.innerHTML=nh;return}}
  var n=0,h="";["m","k","o","g"].forEach(function(k){var L=G[k];if(!L.length)return;L.sort(function(a,b){return(nz(a[1]).indexOf(ws[0])===0?0:1)-(nz(b[1]).indexOf(ws[0])===0?0:1)||(k==="k"?kd(a)-kd(b):0)});n+=L.length;var cap=op[k]?L.length:k==="m"?4:8;
   h+='<p class="sqt" style="--a:'+KN[k][1]+'"><i></i>'+KN[k][0]+'<small>'+L.length+'件</small></p>'+L.slice(0,cap).map(function(x){return '<a class="sqi" href="'+E(x[3])+'"><b>'+E(x[1])+'</b><small>'+E(x[0]==="k"?ktFix(x[2]):x[2])+'</small></a>'}).join("")+(L.length>cap?'<button type="button" class="sqm2" data-k="'+k+'">'+KN[k][0]+'をぜんぶ見る（あと'+(L.length-cap)+'件）</button>':"")});
  R.hidden=false;R.innerHTML=n?h:'<p class="sqm">「'+E(I.value)+'」は見つかりませんでした。店の名前・街の名前（例：梅田、吹田市）・イベントの名前で探してください。</p>'+'<p class="sqm">ほかの探し方：<a href="/odekake">おでかけの一覧</a>・<a href="/kaiten">開店・閉店</a>・<a href="/fudosan-list">街の家と土地</a></p>'}
 I.addEventListener("focus",function(){load(function(){if(I.value)run()})});
 I.addEventListener("input",function(){clearTimeout(tm);tm=setTimeout(function(){load(run)},120)});
 I.addEventListener("keydown",function(e){if(e.key==="Escape"){I.value="";run();I.blur()}if(e.key==="Enter"){var a=R.querySelectorAll("a");e.preventDefault();if(a.length===1){location.href=a[0].getAttribute("href")}else{I.blur();R.scrollIntoView({block:"start",behavior:"smooth"})}}/* 12/17 夜 C-1：「京都」で Enter すると候補の1つ目（不動産の街）へ飛んでいた → 候補が1つの時だけ飛び、それ以外は候補の一覧を見せる */})}
/* 12/6 owner「常に見てもらえるHP・使いやすく」→ わたしの街：街を1回選ぶと、その街の もうすぐ開くお店・閉まるお店・今週のおでかけ を毎日ここに（/shin/mine.json・この端末だけに覚える） */
function mine(){var B=D.getElementById("smn");if(!B)return;var J=null,me=null,pf=null,AR='<svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6"/></svg>';
 try{me=JSON.parse(localStorage.getItem("tn_mine")||"null")}catch(e){}
 function E(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
 function get(f){if(J)return f();fetch("/shin/mine.json").then(function(r){return r.json()}).then(function(j){J=j;f()}).catch(function(){B.innerHTML='<p class="smp">いま読み込めませんでした。少し後でもう一度開いてください。</p>'})}
 function city(n){var m=/^(.+?市)(.+区)$/.exec(n||"");return m?m[1]:null}
 function pick(t,k,cap){var L=[],u={},sc="";[[t[0],""],[city(t[0]),city(t[0])],["@"+t[1],t[1]+"ぜんたい"]].forEach(function(q){if(!q[0]||L.length>=cap)return;var r=(J.d[q[0]]||{})[k]||[];r.forEach(function(x){var nk=x[0].replace(/[\s　]|20\d\d/g,"");if(L.length<cap&&!u[nk]&&!L.some(function(y){var yk=y[0].replace(/[\s　]|20\d\d/g,"");return yk.indexOf(nk)===0||nk.indexOf(yk)===0})){u[nk]=1;L.push(x);if(q[1]&&!sc)sc=q[1]}})});return{L:L,sc:sc}}
 function sec(t,k,ttl,cap,col){var r=pick(t,k,cap);if(!r.L.length)return"";return '<div class="sms" style="--a:'+col+'"><p class="smt"><i></i>'+ttl+(r.sc?'<small>'+E(r.sc)+'もふくむ</small>':'')+'</p>'+r.L.map(function(x){return '<a class="smr" href="'+E(x[1])+'"><span><b>'+E(x[0])+'</b><small>'+E(x[2])+'</small></span>'+AR+'</a>'}).join("")+'</div>'}
 /* 12/19 第3案の4（owner「マイタウン長くてウザい」→「月に任せる」）：長いカードをやめ1行のガラスの帯。街を選んだ後は帯に街の名前、押すとその街のお知らせが開く */
 var PIN='<span class="smpin"><svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg></span>';
 function band(b,s,f){B.classList.add("smone");B.classList.remove("smopen");B.innerHTML='<button type="button" class="smbd">'+PIN+'<span class="smbt"><b>'+b+'</b><small>'+s+'</small></span><span class="smch">\u203a</span></button>';B.querySelector(".smbd").onclick=f}
 function show(open){var t=null;J.tw.forEach(function(x){if(me&&x[0]===me[0]&&x[1]===me[1])t=x});if(!t){me=null;return intro()}
  if(open!==true)return band(E(t[0]),"この街のお店とおでかけ",function(){show(true)});B.classList.remove("smone");B.classList.add("smopen");
  var h=sec(t,"k","もうすぐ開くお店",3,COL.kt[0])+sec(t,"o","今週のおでかけ",3,COL.od[0])+sec(t,"c","閉まるお店",2,"#8E8E93");
  B.innerHTML='<div class="smh"><span class="son"><i style="--a:'+COL.ie[0]+'"></i>MY TOWN</span><button type="button" class="smx">街を変える</button></div><h2 class="smn1">'+E(t[0])+'<small>'+E(t[1])+'</small></h2>'+(h||'<p class="smp">今週、この街のお知らせはまだありません。毎日ここに入れ替わって出ます。</p>')+(t[2]?'<a class="smf" href="/machi/'+E(t[2])+'"><span>'+E(t[0])+'の家と土地'+(t[3]!=null?'<small>地価 1年で '+(t[3]>0?"+":"")+t[3]+'%</small>':'')+'</span>'+AR+'</a>':'');
  B.querySelector(".smx").onclick=function(){picker()}}
 function intro(){band("わたしの街を選ぶ","近くの催しが先に出ます",function(){get(picker)})}
 function picker(){B.classList.remove("smone");B.classList.add("smopen");var P=[];J.tw.forEach(function(x){if(P.indexOf(x[1])<0)P.push(x[1])});if(!pf)pf=(me&&me[1])||P[0];
  B.innerHTML='<div class="smh"><span class="son"><i style="--a:'+COL.ie[0]+'"></i>MY TOWN</span>'+(me?'<button type="button" class="smx smrm">街を外す</button><button type="button" class="smx smx1">やめる</button>':'')+'</div><h2 class="smn1">街を選ぶ</h2><input class="smq" type="search" placeholder="街の名前で探す（例：'+E(J.tw[0][0])+'）" aria-label="街の名前で探す"><div class="smc" role="tablist">'+P.map(function(p){return '<button type="button" role="tab" data-p="'+E(p)+'" aria-selected="'+(p===pf)+'">'+E(p)+'</button>'}).join("")+'</div><div class="smg"></div>';
  var q=B.querySelector(".smq"),g=B.querySelector(".smg");
  function list(){/* 12/14 夜の UI/UX 調べ：「大阪府大阪市都島区」「東京都千代田区」のように府県から打つと0件だった → 先頭の府県は外して照合（府県が合う街だけ） */var w=q.value.replace(/[\s　]/g,""),wp="",mm=w.match(/^(東京都|北海道|大阪府|京都府|[^\s]{2,3}県)(.+)$/);if(mm){wp=mm[1].replace(/[都府県]$/,"");w=mm[2]}var KN=function(z){return (z||"").replace(/[\u30a1-\u30f6]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-96)}).normalize("NFD").replace(/[\u3099\u309a]/g,"")},wk=/^[\u3041-\u309f\u30a1-\u30fcー]+$/.test(w)?KN(w):"";/* 12/15 ひらがな・カタカナの読みでも探す（濁点は無視） */var L=J.tw.filter(function(x){return w?(x[0].indexOf(w)>=0||(wk&&KN(x[5]).indexOf(wk)>=0))&&(!wp||x[1]===wp):x[1]===pf}).slice(0,80);g.innerHTML=L.length?L.map(function(x){return '<button type="button" data-n="'+E(x[0])+'" data-p="'+E(x[1])+'">'+E(x[0])+(w?'<small>'+E(x[1])+'</small>':'')+'</button>'}).join(""):'<p class="smp">見つかりませんでした。区・市・町の名前か、ひらがなの読みで探してください。<button type="button" class="smr" onclick="var q=this.closest(\'section\').querySelector(\'.smq\');q.value=\'\';q.dispatchEvent(new Event(\'input\'))">府県の一覧にもどる</button></p>';B.querySelector(".smc").style.display=w?"none":""}
  q.oninput=list;B.querySelector(".smc").onclick=function(e){var b=e.target.closest("button");if(!b)return;pf=b.dataset.p;[].forEach.call(this.children,function(c){c.setAttribute("aria-selected",c===b)});list()};
  g.onclick=function(e){var b=e.target.closest("button");if(!b||!b.dataset.n)return;me=[b.dataset.n,b.dataset.p];try{localStorage.setItem("tn_mine",JSON.stringify(me))}catch(e){}show();B.scrollIntoView({block:"nearest",behavior:"smooth"})};
  var x=B.querySelector(".smx1");if(x)x.onclick=show;/* 12/22 UIUX C-1：街を選んだ後、選ぶ前（全体）に戻す道が無かった → 「街を外す」 */var rm=B.querySelector(".smrm");if(rm)rm.onclick=function(){me=null;try{localStorage.removeItem("tn_mine")}catch(e){}intro()};list()}
 if(me)get(show);else intro()}
/* 12/17 owner「HPリニューアル」見本（kanri/kaizou/hyoushi-mihon-1217.png）：1画面目は「今日・今週末・わたしの街」と答えのカード（日・時間・場所・料金）。データは build（ix.answers）が作る d.ans */
/* 12/26 0時から朝の作り直しまで「今日」がきのうの催しのままだった：日付が変わったら、入れてあるあしたの分に替える（それより古ければ終わった物を外す） */
function hiJ(){return new Date(Date.now()+9*36e5).toISOString().slice(0,10)}
function hiKae(A){var n=hiJ();if(!A||!A.d||n<=A.d)return A&&A.hi||0;if(A.tm&&A.tm.d===n){A.td=A.tm.l;A.d=n;return A.hi=A.nt=A.tm.n}A.td=(A.td||[]).filter(function(x){return !x.e||x.e>=n});A.d=n;return 0}
/* 検索の下の候補の3つ目は時期で替える */function SUGK(){var m=hiJ().slice(5);return m>="11-01"&&m<="12-25"?["クリスマス","クリスマス"]:m>="12-26"||m<="01-07"?["初詣","","/hatsumode"]:["展覧会","","/tenrankai"]}
function ans(A){var o='<nav class="sowe" aria-label="いつ行く"><a href="/ima"><b>きょう行ける</b><small>いま開いている所</small></a><a href="/odekake?w=we"><b>今週末</b><small>土日に行けるおでかけ</small></a></nav>';
  if(!A||!(A.td||[]).length&&!(A.we||[]).length)return o;
  var E=function(x){return String(x==null?"":x).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})},md=function(d){var m=/^\d{4}-(\d\d)-(\d\d)/.exec(d||"");return m?(+m[1])+"/"+(+m[2]):""};
  /* 12/19 第3案の3（owner「月に任せる」）：日付の箱（.sad）をやめ、写真84pxを左・題の上に青い小さな字「12/20 まで」・題は字の種類の変わり目だけで折る */
  var WB=function(t){var o="",p=-1;String(t||"").split("").forEach(function(c){if(c==="・"){o+="\u2060・\u200b";p=-1;return}var k=/[\u4e00-\u9fff\u3005]/.test(c)?1:/[\u3040-\u309f]/.test(c)?2:/[\u30a0-\u30ff\u30fc]/.test(c)?3:/[A-Za-z0-9]/.test(c)?4:0;if(p>0&&k>0&&k!==p&&k!==2&&!/[\u30fc\u30c3\u3063\u30e3\u30e5\u30e7\u3083\u3085\u3087\u30a1\u30a3\u30a5\u30a7\u30a9]/.test(c))o+="\u200b";o+=c;p=k});return o};
  var NI=0;/* 12/19 owner「起動時の動作確認した？」：最初の3枚は先に読む */
  function card(x,we){var dd=we?E(A.sat)+" "+E(x.dd||"土・日"):(x.e===A.d?"きょうまで":md(x.e)+" まで");
    /* 12/20 手本O③：札の横にきょうの時間（「〜17:00」）・O①：料金の札は写真の左上 */var hm=/(\d{1,2}:\d\d)\s*[-〜~～]\s*(\d{1,2}:\d\d)/.exec(x.h||"");if(!we&&hm)dd+='<span class="sahm">〜'+hm[2]+'</span>';var yn=x.yen||(x.f?"無料":"");
    /* 1/2 場所の札に説明の文や途中で切れた時間が出ていた→「。」の前だけ。題の終わりの（会場名）が場所と同じ時は題から外す */var vv=String(x.v||x.p||"").split("。")[0],tt=String(x.t||"").replace(/（([^（）]+)）$/,function(m,n){return n&&vv.indexOf(n)>=0?"":m});
    var sub=[hm&&!we?"":x.h,vv].filter(Boolean).map(E).join("・");
    return '<a class="sac" href="'+(x.o?"/o/"+E(x.o):"/odekake")+'">'+(x.im?'<img class="sai" src="'+E(x.im.indexOf("/")>=0?x.im:"/assets/ph/m/"+x.im)+'"'+(x.im.indexOf("/")>=0?'':' onerror="this.onerror=null;this.src=this.src.replace(\'/ph/m/\',\'/ph/\')"')+' alt="" '+(NI++<2?'loading="eager" fetchpriority="high"':'loading="lazy"')+' decoding="async">':'')+(yn?'<i class="yen'+(yn==="無料"?" fr":"")+'">'+E(yn)+'</i>':'')+'<span class="sab"><i class="sakd">'+dd+'</i><b>'+E(WB(tt))+'</b><small>'+sub+'</small></span></a>'}
  function list(k){var L=A[k]||[];return L.map(function(x){return card(x,k==="we")}).join("")+'<a class="sam" href="'+(k==="we"?"/odekake?w=we":"/ima?m=0")+'">'+(k==="we"?"今週末に行ける "+(A.nw||"")+"件すべて":"きょう行ける "+(A.ntd||A.nt||"")+"件すべて")+' →</a>'}
  setTimeout(function(){var R=D.getElementById("san");if(!R)return;R.addEventListener("click",function(e){var b=e.target.closest("button[data-t]");if(!b)return;
    [].forEach.call(R.querySelectorAll("button[data-t]"),function(x){var on=x===b;x.classList.toggle("on",on);x.setAttribute("aria-selected",on)});
    if(b.dataset.t==="me"){var m=D.getElementById("smn")||D.querySelector(".smn");if(m)m.scrollIntoView({block:"start",behavior:"smooth"});return}
    R.querySelector(".sal").innerHTML=list(b.dataset.t)})},0);
  return '<section class="san" id="san" aria-label="今日・今週末に行ける所"><div class="satb" role="tablist"><button type="button" role="tab" data-t="td" class="on" aria-selected="true">今日</button><button type="button" role="tab" data-t="we" aria-selected="false">今週末</button><button type="button" role="tab" data-t="me" aria-selected="false">わたしの街</button></div><div class="sal">'+list("td")+'</div></section>'}
function doors(){var S_=window.SHIN,M=D.getElementById("main");if(K!=="top"||!S_||!M||!S_.data||!S_.data.od||!S_.data.ie||!S_.data.kau||!S_.data.kai||D.querySelector(".sodr"))return;
  try{var _k=S_.data.kai;if(_k&&_k.x&&mdCmp(_k.x.d)<0){_k.x=[].concat(_k.l||[]).filter(function(q){return mdCmp(q.d)>=0})[0]||null}}catch(e){}var d=S_.data,rn=(S_.reg&&S_.reg.n)||"関西",ph=(d.od.ph||[])[0],AR='<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
   wd=["SUN","MON","TUE","WED","THU","FRI","SAT"],t=new Date(),dt=wd[t.getDay()]+" "+(t.getMonth()+1)+"."+t.getDate()+" — "+(rn==="関西"?"KANSAI":"KANTO");
  function door(k,en,ttl,line,live,href,bg){return '<a class="sod" href="'+href+'" style="--a:'+COL[k][0]+'">'+bg+'<i class="sog"></i><span class="son"><i></i>'+en+'</span><h3>'+ttl+'</h3><p>'+line+'</p><span class="sol"><span>'+live+'</span><span class="sga">'+AR+'</span></span></a>'}
  var SQ={fuyu:["冬の"+rn+"、","今週はどこへ。"],haru:["春の"+rn+"、","今週はどこへ。"],natsu:["夏の"+rn+"、","今週はどこへ。"],aki:["秋の"+rn+"、","今週はどこへ。"]}[SEASON];
  /* 12/19 未来的な形 第2版（動き比べの B＝html.mr だけ）：日付の行と1文の代わりに、大きな細い日付と「きょう〇件」の計器。検索の後ろにぼかしの膜と候補5つ */
  var MR=(AB5(),H.classList.contains("mr")),HI=hiKae(d.ans),ntd=HI||(d.od&&d.od.n)||(d.ans&&d.ans.nt)||0,/* 12/20 手本：「きょう145」と板の「142 開催中」が食い違った → 板と同じ開催中の数 */
   hud=MR?'<div class="k5hud"><div class="k5d"><b>'+(t.getMonth()+1)+'<i>.</i>'+("0"+t.getDate()).slice(-2)+'</b><span><em>'+wd[t.getDay()]+'</em>'+(rn==="関西"?"KANSAI":"KANTO")+'</span></div>'+(ntd?'<div class="k5live"><i></i>開催中 <b data-to="'+ntd+'">0</b> 件</div>':'')+'</div><div class="k5veil" aria-hidden="true"></div>':'<p class="soe">'+dt+'</p><p class="sotg">'+rn+'のおでかけ・新しいお店・家の値段が、毎日わかる。</p>',
   sug=MR?'<div class="k5sug">'+[["きょう無料","無料"],["イルミネーション","イルミネーション"],SUGK(),["雨でもOK","屋内"],["新しいお店","","/kaiten"]].map(function(x){return '<a href="'+(x[2]||"#")+'"'+(x[1]?' data-q="'+x[1]+'"':'')+'>'+x[0]+'</a>'}).join("")+'</div>':'';
  /* 12/20 19時 手本E：帯の最後「きょう行ける145件」と計器の「開催中142」をそろえる */if(d.ans&&ntd)d.ans.ntd=ntd;if(HI&&d.od)d.od.n=HI;
  var h='<section class="sodr">'+hud+''+'<h1 class="vh" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">'+S_.reg.brand+'</h1><div class="sq" id="sq"><label class="sqb"><svg viewBox="0 0 24 24"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input type="search" enterkeyhint="search" placeholder="店・街・イベントを探す" aria-label="店・街・イベントを探す"></label><div class="sqr" hidden></div>'+sug+'</div>'+ans(d.ans)+'<div class="smn" id="smn"></div><div class="sods">'+
   door("od","ODEKAKE","おでかけ","いま開催中のイベントを、写真と日付で探す","<b>"+d.od.n+"</b>件 開催中","/odekake",ph?'<img class="sop" src="'+(ph.im.indexOf("/")>=0?ph.im:"/assets/ph/"+ph.im)+'" alt="" fetchpriority="high">':'')+
   door("ie","HOME &amp; LAND","家と土地","自分の街の家と土地が、いくらか分かる",rn+" <b>"+d.ie.n+"</b>の街","/fudosan-list",'<canvas data-s="ie"></canvas>')+
   door("ka","SHOPPING","おかいもの","水・お米・洗剤を、いちばん安い店で買う","<b>"+d.kau.n+"</b>種類 ・ 楽天 Yahoo! Amazon","/okaimono",'<canvas data-s="ka"></canvas>'+((d.kau.ks||[]).filter(function(q){return q.img}).length?'<span class="sokp">'+(d.kau.ks||[]).filter(function(q){return q.img}).slice(0,3).map(function(q){return '<img src="'+q.img+'" alt="" loading="lazy" decoding="async">'}).join("")+'</span>':''))+
   door("kt","NEW SHOPS","開店閉店","近くに来るお店と、閉まるお店","これから <b>"+d.kai.n+"</b>店","/kaiten",(function(){var q=d.kai.x&&d.kai.x.im?d.kai.x:((d.kai.l||[])[0]);return q&&q.im?'<img class="sop sokt" src="'+(q.im.indexOf("/")>=0?q.im:"/assets/ph/m/"+q.im)+'" alt="" loading="lazy" decoding="async">':'<canvas data-s="kt"></canvas>'})())+
   '</div></section>';
  M.insertBefore(D.createRange().createContextualFragment(h),M.firstChild);H.classList.add("sotop");
  try{mine()}catch(e){}try{qbox()}catch(e){}try{saved()}catch(e){}rv();
  [].forEach.call(D.querySelectorAll(".sod canvas"),doorSkyC);
  D.addEventListener("pointerdown",function(e){var o=e.target.closest&&e.target.closest(".sod");if(!o)return;var r=o.getBoundingClientRect();o.style.setProperty("--mx",(e.clientX-r.left)+"px");o.style.setProperty("--my",(e.clientY-r.top)+"px");o.classList.add("lit");setTimeout(function(){o.classList.remove("lit")},420)})}
css.textContent+="\n"+[
"html.sotop #main>*:not(.sodr):not(.ix){display:none}",
".sodr{position:relative;z-index:2;padding:0 16px;max-width:560px;margin:0 auto}",
/* 12/13 競合くらべ ✕「表紙の1画面目の写真」：開店閉店の扉は今いちばん新しい開店の写真・おかいものの扉は品物の写真3つ */
".sokp{position:absolute;top:14px;right:14px;display:flex;gap:6px;z-index:1}",".sod .sokt{filter:brightness(.6) saturate(1.1)}",".sokp img{width:52px;height:52px;border-radius:12px;background:#fff;object-fit:contain;box-shadow:0 4px 12px rgba(0,0,0,.18)}",
/* 12/6 owner「なんなんこの上のやつ」：街ページ（main.m2）は位置が無く、空の絵（z0）の下に題が隠れていた */
"html.sora main.m2{position:relative;z-index:1}",
".soe{font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.24em;margin:56px 0 10px;opacity:.9;text-shadow:0 0 6px var(--sora-halo),0 0 2px var(--sora-halo)}",
".sotg{font:600 13px/1.5 var(--sans,system-ui);margin:-2px 0 12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 0 10px var(--sora-halo),0 0 4px var(--sora-halo),0 0 2px var(--sora-halo)}",
/* 見本 ?sora3=1：景色を見せる余白・季節の一文（明朝）・ロゴは丸い白地の上に */
".stl{position:absolute;left:0;right:0;z-index:3;pointer-events:none}.stb{position:absolute;width:30px;height:30px;margin:-15px 0 0 -15px;padding:0;border:0;background:none;cursor:pointer;pointer-events:auto;-webkit-tap-highlight-color:transparent}.stb::before{content:'';position:absolute;left:50%;top:50%;width:var(--s);height:var(--s);margin:calc(var(--s)/-2) 0 0 calc(var(--s)/-2);border-radius:50%;background:radial-gradient(circle,#fff 0,#FFE2A8 28%,rgba(255,190,110,.55) 52%,rgba(255,170,90,0) 72%);transform:scale(1.6);animation:stbk 4s ease-in-out infinite}html:not(.nt) .stb::before{background:radial-gradient(circle,#fff 0,#fff 30%,rgba(224,97,58,.85) 42%,rgba(224,97,58,0) 70%)}@keyframes stbk{50%{opacity:.6}}",
".stp{position:absolute;z-index:5;width:260px;padding:14px 14px 10px;border-radius:18px;background:rgba(255,255,255,.96);color:#1d1d1f;box-shadow:0 18px 40px -14px rgba(0,0,0,.45);pointer-events:auto;text-align:left}html.nt .stp{background:rgba(24,26,40,.97);color:#f5f5f7}.stp b{font-size:16px}.stp small{margin-left:8px;opacity:.6;font-size:12px}.stp a{display:block;padding:9px 0;border-top:1px solid rgba(127,127,140,.2);color:inherit!important;text-decoration:none;font-size:14px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.stp a:first-of-type{margin-top:8px}.stp i{font-style:normal;font-size:11px;font-weight:700;margin-right:8px;opacity:.6}.stm{width:100%;margin-top:8px;min-height:40px;border:0;border-radius:99px;background:#1d1d1f;color:#fff!important;font:600 13px/1 inherit;font-family:inherit}html.nt .stm{background:#f5f5f7;color:#1d1d1f!important}",
/* 12/6 23:10 owner「灯りいらん」「デザインもっとクオリティ上げろ」：見本 ?sora3=1 の仕上げ（字・余白・そろえ・ガラス） */
"/*V2S*/html.s3 body{font-feature-settings:'palt' 1;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}html.s3 .sodr{--gl:rgba(255,255,255,.62);--gb:rgba(255,255,255,.78);--gh:rgba(17,24,39,.07);--gs:0 1px 2px rgba(16,24,40,.05),0 18px 36px -18px rgba(28,48,96,.28);--ink:#14161c;--sub:#5d6270;--acc:#2F66D9}html.nt.s3 .sodr{--gl:rgba(18,22,42,.5);--gb:rgba(255,255,255,.12);--gh:rgba(255,255,255,.06);--gs:0 24px 48px -24px rgba(0,0,0,.7);--ink:#f3f4f8;--sub:#a3a8b8;--acc:#8FB0FF}html.s3 .soe{margin:150px 0 12px;font-size:11px;letter-spacing:.28em}html.s3 .sq{margin-bottom:14px}html.s3 .sqb{height:54px!important;border-radius:18px!important;background:var(--gl)!important;border:1px solid var(--gb)!important;box-shadow:var(--gs)!important;-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5);max-width:none!important;width:100%!important;box-sizing:border-box}html.s3 .sqb input{font-size:16px!important;color:var(--ink)!important}html.s3 .smn{border-radius:24px;padding:22px 20px 20px;background:var(--gl);border:1px solid var(--gb);box-shadow:var(--gs);color:var(--ink);-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5)}html.s3 .smn1{font-size:24px!important;font-weight:700!important;letter-spacing:.02em;margin:10px 0 6px!important}html.s3 .smp{font-size:14px!important;line-height:1.7!important;color:var(--sub)!important;word-break:keep-all;overflow-wrap:anywhere}html.s3 .smp b{color:var(--ink)}html.s3 .smb{height:48px;border-radius:14px!important;background:var(--acc)!important;color:#fff!important;font-weight:700!important;letter-spacing:.06em;box-shadow:0 10px 24px -12px var(--acc)!important;border:0!important}html.nt.s3 .smb{color:#0b1020!important}html.s3 .sods{gap:12px;margin-top:14px}html.s3 .sod{border-radius:24px;min-height:196px;padding:22px 22px 20px;box-shadow:0 1px 2px rgba(0,0,0,.06),0 22px 40px -24px rgba(10,20,50,.55)}html.s3 .sod::before{background:linear-gradient(180deg,rgba(6,8,20,0) 20%,rgba(6,8,20,.62) 100%)}html.s3 .sod h3{font-size:28px;font-weight:700;letter-spacing:.02em;margin-top:52px}html.s3 .sod p{font-size:14px;opacity:.9;margin:0}html.s3 .sod .sol{border-top-color:rgba(255,255,255,.22)}html.s3 .sod .sol b{font-family:Inter,system-ui,sans-serif;font-weight:600;font-size:22px;letter-spacing:-.01em;margin-right:3px}html.s3 .sod .sga{width:38px;height:38px;background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.28);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}html.s3 .nxkd .sop{filter:blur(18px) saturate(1.25) brightness(.9);transform:scale(1.25)}html.s3 .nxkd .nxov{display:none}html.s3 .nxka{background:radial-gradient(120% 90% at 100% 0,#3fae8a 0,transparent 55%),radial-gradient(90% 90% at 0 100%,#0f4c4a 0,transparent 60%),linear-gradient(160deg,#1f6f5c,#0d3b3c)!important}html.s3 .nxka canvas{opacity:.35}html.s3 .nxsi{border-radius:14px!important;box-shadow:0 6px 16px -8px rgba(0,0,0,.45)!important}html.s3 .nxmg{margin:40px 0 0!important;padding:0!important;max-width:none!important}html.s3 .nxmg>h2{display:flex;align-items:baseline;justify-content:space-between;font-size:21px!important;font-weight:700!important;letter-spacing:.03em;margin:0 0 14px!important;padding:0!important;color:var(--ink)}html.s3 .nxmg>h2 a{font-size:13px!important;font-weight:600;color:var(--acc)!important;letter-spacing:.04em;text-decoration:none}html.s3 #nxny .nyg,html.s3 .nyg{display:block!important;border-radius:22px;overflow:hidden;background:var(--gl);border:1px solid var(--gb);box-shadow:var(--gs);-webkit-backdrop-filter:blur(22px) saturate(1.5);backdrop-filter:blur(22px) saturate(1.5)}html.s3 #nxny .nyg a,html.s3 .nyg a{position:relative;display:block;padding:15px 44px 14px 18px!important;border:0!important;border-radius:0!important;border-top:1px solid var(--gh)!important;color:var(--ink)!important;background:none!important}html.s3 .nyg a:first-child{border-top:0!important}html.s3 .nyg a::after{content:'';position:absolute;right:20px;top:50%;width:8px;height:8px;margin-top:-5px;border-right:2px solid var(--sub);border-top:2px solid var(--sub);transform:rotate(45deg);opacity:.55}html.s3 .nyg a:active{background:var(--gh)!important}html.s3 .nyg b{font-size:15.5px!important;font-weight:700!important;letter-spacing:.02em}html.s3 .nyg small{font-size:12.5px!important;color:var(--sub)!important;margin-top:3px!important}html.s3 .nyg a:first-child b{color:var(--acc)}html.s3 .nxmgg{scroll-snap-type:x mandatory;gap:14px!important;padding-bottom:6px}html.s3 .nxmgc{scroll-snap-align:start}html.s3 .nxmgi{border-radius:18px!important;box-shadow:0 14px 28px -18px rgba(10,20,50,.6)}html.s3 .nxmgc b{font-size:15px!important;font-weight:700!important;line-height:1.4!important;margin-top:10px!important;color:var(--ink)!important;display:-webkit-box!important;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}html.s3 .nxmgc small{font-size:12.5px!important;color:var(--sub)!important}html.s3 .sohi{margin-top:40px!important;border-radius:22px!important;padding:18px 20px!important;background:var(--gl)!important;border:1px solid var(--gb)!important;box-shadow:none!important;color:var(--sub)!important;font-size:13.5px!important;line-height:1.75!important;-webkit-backdrop-filter:blur(22px);backdrop-filter:blur(22px)}html.s3 .sohi b{color:var(--ink);font-size:14.5px}@media (min-width:1000px){html.s3 .soe{margin-top:120px}html.s3 .smn{display:grid;grid-template-columns:1fr auto;column-gap:40px;align-items:center;padding:26px 30px}html.s3 .smn>*{grid-column:1}html.s3 .smn>.smb{grid-column:2;grid-row:1/span 3;width:220px;margin:0!important}html.s3 .sods{gap:16px;margin-top:16px}html.s3 .sod{min-height:240px;padding:26px}html.s3 .sod h3{font-size:32px;margin-top:70px}html.s3 #nxny .nyg,html.s3 .nyg{display:grid!important;grid-template-columns:1fr 1fr}html.s3 .nyg a:nth-child(2){border-top:0!important}html.s3 .nyg a:nth-child(odd):not(:first-child),html.s3 .nyg a:first-child{border-right:0}html.s3 .nyg a:nth-child(even){border-left:1px solid var(--gh)!important}html.s3 .nyg a:first-child:nth-last-child(odd){grid-column:auto!important}}html.s3 .sq,html.s3 .sqb{max-width:none!important;width:100%!important}html.s3 .nxkd{background:radial-gradient(110% 90% at 100% 0,#8b6fd6 0,transparent 55%),radial-gradient(100% 100% at 0 100%,#2b2a6b 0,transparent 60%),linear-gradient(160deg,#4a3f97,#1d1b45)!important}html.s3 .sodr{display:flex;flex-direction:column}html.s3 .sodr>.nxmg:has(.nyg){order:2}html.s3 .sodr>.sohi{order:3}html.s3 .soe{margin-top:76px}html.s3 .smn:has(>.smp):has(>.smb){display:grid;grid-template-columns:1fr auto;column-gap:14px;align-items:center;padding:14px 14px 14px 18px}html.s3 .smn:has(>.smp):has(>.smb)>*{grid-column:1}html.s3 .smn:has(>.smp):has(>.smb)>.smp{display:none}html.s3 .smn:has(>.smp):has(>.smb)>.smn1{font-size:18px!important;margin:4px 0 0!important}html.s3 .smn:has(>.smp):has(>.smb)>.smb{grid-column:2;grid-row:1/span 2;width:auto;height:42px;padding:0 18px;margin:0!important;font-size:14px}@media (max-width:999px){html.s3 .sods{grid-template-columns:1fr 1fr;gap:10px}html.s3 .sod{min-height:150px;padding:14px 14px 12px;border-radius:20px}html.s3 .sod h3{font-size:21px;margin:30px 0 2px}html.s3 .sod p,html.s3 .sod .nxsh,html.s3 .sod .sga{display:none!important}html.s3 .sod .son{font-size:9.5px;letter-spacing:.18em}html.s3 .sod .sol{border-top:0;padding-top:0;margin-top:2px}html.s3 .sod .sol b{font-size:18px}html.s3 .sod .sol>span:first-child{font-size:12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}html.s3 .nxmg{margin-top:30px!important}}@media (min-width:1000px){html.s3 .soe{margin-top:96px}}/*V2E*/",
"html.s3 .brand img{box-sizing:border-box;width:44px!important;height:44px!important;padding:4px;border-radius:50%;background:radial-gradient(circle at 50% 40%,#fff 0,#fff 62%,#FFF4EC 100%);box-shadow:0 0 0 1px rgba(255,255,255,.9),0 6px 18px -6px rgba(40,60,120,.45)}html.nt.s3 .brand img{content:url("+(/kanto|lifenote/.test(location.hostname)?"/logo-s.png":"/assets/logo-s.png")+"?v=3);box-shadow:0 0 0 1px rgba(255,236,210,.8),0 0 22px 2px rgba(255,214,160,.45)}",
".soh1{font-weight:600;font-size:clamp(24px,7vw,30px);line-height:1.25;margin:0;text-shadow:0 0 18px var(--sora-halo)}",
".sodr .sold{margin:10px 0 0;font-size:14px;opacity:.85;text-shadow:0 0 14px var(--sora-halo)}",
".sods{display:grid;gap:14px;margin-top:22px}",
"@media (min-width:1000px){.sodr{max-width:1000px}.sods{grid-template-columns:1fr 1fr;gap:18px}.sods .sod{min-height:230px}}",
".sod{--a:#E0613A;position:relative;display:block;border-radius:26px;overflow:hidden;min-height:184px;padding:20px;color:#fff!important;text-decoration:none;isolation:isolate;box-shadow:0 18px 40px -22px var(--a);transition:transform .35s cubic-bezier(.2,.8,.2,1)}",
".sod:active{transform:scale(.985)}",
".sod .sop,.sod canvas{position:absolute;inset:0;z-index:-2;width:100%;height:100%;object-fit:cover}",
".sod::before{content:'';position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(0,0,0,.05) 25%,rgba(6,6,24,.55) 100%)}",
".sod::after{content:'';position:absolute;inset:0;z-index:1;pointer-events:none;border-radius:inherit;opacity:0;transition:opacity .5s;background:radial-gradient(220px circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.28),transparent 60%);box-shadow:inset 0 0 0 1px rgba(255,255,255,.35)}",
".sod.lit::after{opacity:1;transition:opacity .08s}",
".sog{position:absolute;z-index:-1;width:260px;height:260px;right:-70px;top:-90px;border-radius:50%;background:radial-gradient(closest-side,color-mix(in oklab,var(--a) 85%,#fff),transparent);filter:blur(10px);opacity:.8;animation:sora-br 6s ease-in-out infinite}",
"@keyframes sora-br{50%{opacity:.5;transform:scale(1.08)}}",
".son{display:flex;align-items:center;gap:8px;font:500 11px/1 Inter,system-ui,sans-serif;letter-spacing:.24em;opacity:.92}",
".son i{width:8px;height:8px;border-radius:9px;background:color-mix(in oklab,var(--a) 70%,#fff);box-shadow:0 0 12px color-mix(in oklab,var(--a) 70%,#fff)}",
".sod h3{font-size:26px;font-weight:600;margin:46px 0 4px;color:#fff}",
".sod p{margin:0;font-size:14px;opacity:.92}",
".sol{display:flex;align-items:center;justify-content:space-between;margin-top:14px;padding-top:12px;border-top:1px solid rgba(255,255,255,.28);font-size:13px}",
".sol b{font:500 20px/1 Inter,system-ui,sans-serif;margin-right:4px}",
".sga{width:36px;height:36px;border-radius:99px;display:grid;place-items:center;background:rgba(255,255,255,.22)}",
".sga svg{width:16px;height:16px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}",
".svw{display:flex;flex-wrap:wrap;align-items:flex-start;gap:8px;margin:10px 0 4px}.svw .svb{margin:0}",
".svc{position:relative}.svc summary{list-style:none;display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid rgba(127,127,140,.35);background:rgba(255,255,255,.9);color:#1d1d1f;font-size:14px;font-weight:600;cursor:pointer}.svc summary::-webkit-details-marker{display:none}",
".svc>summary{height:40px!important;min-height:0!important;margin:0!important;padding:0 16px!important;border:1px solid rgba(127,127,140,.35)!important;box-shadow:none!important}.svc>summary::after,.svc>summary::before{display:none!important;content:none!important}",
".svc>div a,html body .svw .svc>div a{color:#1d1d1f!important;-webkit-text-fill-color:#1d1d1f!important;opacity:1!important}html.nt .svc>div a,html.nt body .svw .svc>div a{color:#f5f5f7!important;-webkit-text-fill-color:#f5f5f7!important}",
".svc summary svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round}",
".svc>div{position:absolute;z-index:30;left:0;top:46px;min-width:220px;padding:8px;border-radius:16px;background:#fff;color:#1d1d1f;box-shadow:0 18px 40px -16px rgba(0,0,0,.35);display:flex;flex-direction:column}",
".svc>div a{display:flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;color:inherit!important;text-decoration:none;font-size:15px;font-weight:600}.svc>div a:active{background:rgba(127,127,140,.12)}.svc>div small{padding:6px 12px 4px;font-size:12px;opacity:.65;line-height:1.5}",
"html.nt .svc summary{background:rgba(20,20,32,.8);color:#f5f5f7}html.nt .svc>div{background:#1c1c28;color:#f5f5f7}",
".svb{display:inline-flex;align-items:center;gap:8px;margin:10px 0 4px;min-height:40px;padding:0 16px;border-radius:99px;border:1px solid rgba(224,69,123,.45);background:rgba(255,255,255,.9);color:#B0245A;font:600 14px/1 inherit;font-family:inherit;cursor:pointer}",
".svb svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linejoin:round}.svb.on{background:#E0457B;border-color:#E0457B;color:#fff}.svb.on svg{fill:currentColor}",
"html.nt .svb{background:rgba(20,20,32,.8);color:#FF8FB5;border-color:rgba(255,143,181,.5)}html.nt .svb.on{background:#E0457B;color:#fff}",
".nrx{display:block!important;margin:32px 0 24px!important;text-align:left}.nrx .smb{margin-top:14px}.nrx .smh{min-height:0}.nrx .smn1{margin-top:8px}",
"@media (min-width:1000px){.nrx .sms{display:inline-block;vertical-align:top;width:calc(50% - 14px);margin-right:14px}}",
".svd{margin-top:14px}.svn{font-size:12px;opacity:.6}.svt{flex:none;font-style:normal;font-size:12px;font-weight:600;padding:5px 10px;border-radius:99px;background:rgba(127,127,140,.12)}.svt.hot{background:#E0457B;color:#fff}",
".svp{margin:8px 0 0;font-size:12px;opacity:.6}",
"@media (min-width:1000px){.svd{display:block}}",
".sq{position:relative;margin:0 0 14px}",
".sqb{display:flex;align-items:center;gap:10px;min-height:52px;padding:0 18px;border-radius:99px;background:rgba(255,255,255,.88);-webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);border:1px solid rgba(29,29,31,.08);box-shadow:0 14px 34px -24px rgba(20,20,60,.55);color:#1d1d1f;cursor:text}",
"html.nt .sqb{background:rgba(20,20,32,.74);border-color:rgba(255,255,255,.14);color:#f5f5f7}",".san{margin:12px 0 16px}",".satb{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:12px}",".satb button{height:44px;border-radius:14px;border:1px solid rgba(29,29,31,.1);background:var(--card,rgba(255,255,255,.88));color:inherit;font:600 15px/1 inherit;font-family:inherit;cursor:pointer}",".satb button.on{background:#2f66d8;border-color:#2f66d8;color:#fff}",".sal{display:grid;grid-template-columns:minmax(0,1fr);gap:8px}",".sac{box-sizing:border-box;min-width:0;display:flex;align-items:center;gap:14px;padding:10px 14px 10px 10px;border-radius:20px;background:rgba(255,255,255,.88);border:1px solid rgba(255,255,255,.85);box-shadow:0 8px 26px rgba(40,80,140,.10);color:inherit;text-decoration:none;min-height:64px}",
"@supports ((-webkit-backdrop-filter:blur(1px)) or (backdrop-filter:blur(1px))){.sac{background:rgba(255,255,255,.62);-webkit-backdrop-filter:blur(18px) saturate(1.5);backdrop-filter:blur(18px) saturate(1.5)}}",".sai{flex:0 0 84px;width:84px;height:84px;border-radius:15px;object-fit:cover;background:#e3e9ef}",".sab{flex:1;min-width:0;display:flex;flex-direction:column;justify-content:center;gap:3px}",".sab .sakd{font-style:normal;display:block;font-size:12px;font-weight:700;letter-spacing:.04em;color:#2f6bd8;line-height:1.3}","html.nt .sab .sakd{color:#9db8ff}",".sab b{font-size:15.5px;line-height:1.4;word-break:keep-all;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}",".sab small{font-size:12.5px;opacity:.72;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",".sam{display:block;text-align:right;font-size:13.5px;font-weight:600;color:#2f66d8;text-decoration:none;padding:4px 4px 0}",".sann{margin-top:12px;padding:14px 16px;border-radius:18px;background:linear-gradient(135deg,#2a2463,#463a92);color:#fff}",".sann b{display:block;font-size:14px;margin-bottom:8px}",".sann span{display:flex;flex-wrap:wrap;gap:8px}",".sann a{padding:8px 12px;border-radius:99px;background:rgba(255,255,255,.14);color:#fff;font-size:13px;text-decoration:none}","html.nt .satb button:not(.on),html.nt .sac{background:rgba(22,22,34,.7);border-color:rgba(255,255,255,.12)}","html.nt .sam{color:#9db8ff}",".sowe{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0 14px}",".sowe a{position:relative;display:block;padding:13px 34px 12px 16px;border-radius:20px;background:rgba(255,255,255,.86);-webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);border:1px solid rgba(29,29,31,.08);box-shadow:0 14px 34px -24px rgba(20,20,60,.55);color:#1d1d1f;text-decoration:none;min-width:0}",".sowe a::after{content:\"\";position:absolute;right:16px;top:50%;width:8px;height:8px;margin-top:-5px;border-right:2px solid currentColor;border-top:2px solid currentColor;transform:rotate(45deg);opacity:.45}",".sowe b{display:block;font-size:17px;font-weight:700;letter-spacing:.02em;color:#2F66D9}",".sowe small{display:block;margin-top:2px;font-size:12px;opacity:.7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}",".sowe a:active{transform:scale(.98)}","html.nt .sowe a{background:rgba(20,20,32,.74);border-color:rgba(255,255,255,.14);color:#f5f5f7}","html.nt .sowe b{color:#8FB0FF}","@media (min-width:1000px){.sowe{gap:16px}.sowe a{padding:18px 40px 16px 22px}.sowe b{font-size:19px}.sowe small{font-size:13px}}",
".sqm2{display:block;width:100%;min-height:44px;margin:4px 0 8px;border:0;border-radius:12px;background:rgba(29,29,31,.06);color:inherit;font-size:13px;font-weight:600;font-family:inherit;cursor:pointer}html.nt .sqm2{background:rgba(255,255,255,.12)}",".sqb svg{flex:none;width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;opacity:.55}",
".sqb input{flex:1;min-width:0;border:0;background:transparent;color:inherit;font-size:16px;font-family:inherit;outline:none;height:50px}.sqb input::placeholder{color:inherit;opacity:.55}",
".sqb:focus-within{box-shadow:0 0 0 3px color-mix(in oklab,var(--sora,#8656D9) 45%,transparent),0 14px 34px -24px rgba(20,20,60,.55)}",
".sqr{margin-top:8px;padding:6px 16px 12px;border-radius:22px;background:rgba(255,255,255,.96);border:1px solid rgba(29,29,31,.08);box-shadow:0 22px 44px -26px rgba(20,20,60,.6);color:#1d1d1f;max-height:min(70vh,560px);overflow-y:auto;overscroll-behavior:contain}",
"html.nt .sqr{background:rgba(18,18,28,.96);border-color:rgba(255,255,255,.12);color:#f5f5f7}",
".sqt{display:flex;align-items:center;gap:8px;margin:12px 0 2px;font-size:12px;font-weight:600}.sqt i{width:8px;height:8px;border-radius:9px;background:var(--a)}.sqt small{margin-left:auto;opacity:.55;font-weight:500}",
".sqi{display:flex;flex-direction:column;justify-content:center;gap:2px;min-height:48px;padding:6px 0;color:inherit!important;text-decoration:none;border-top:1px solid rgba(127,127,140,.14)}.sqi b{font-size:15px;font-weight:600;line-height:1.35;overflow:hidden;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;word-break:break-word}.sqi small{font-size:12px;opacity:.65;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
".sqm{margin:10px 0 4px;font-size:14px;line-height:1.7;opacity:.8}",
"@media (min-width:1000px){.sq{max-width:none}}",
".smn{margin:0 0 4px;padding:18px 18px 16px;border-radius:26px;background:rgba(255,255,255,.84);-webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);border:1px solid rgba(29,29,31,.08);box-shadow:0 18px 40px -26px rgba(20,20,60,.5);color:#1d1d1f}",
"html.nt .smn{background:rgba(20,20,32,.72);border-color:rgba(255,255,255,.12);color:#f5f5f7}",
".smn:empty{display:none}",
".smn.smone{padding:0;border-radius:999px;background:rgba(255,255,255,.88);border:1px solid rgba(255,255,255,.9);box-shadow:0 6px 20px rgba(40,80,140,.08)}",
"@supports ((-webkit-backdrop-filter:blur(1px)) or (backdrop-filter:blur(1px))){.smn.smone{background:rgba(255,255,255,.6)}}",
".smbd{display:flex;align-items:center;gap:12px;width:100%;min-height:60px;padding:12px 16px 12px 12px;border:0;background:none;color:#1d2b45;font-family:inherit;text-align:left;cursor:pointer}",
".smpin{flex:none;width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:linear-gradient(135deg,#5b9bff,#2f6bd8)}.smpin svg{width:18px;height:18px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}",
".smbt{flex:1;min-width:0;display:flex;flex-direction:column;line-height:1.35}.smbt b{font-size:14.5px;font-weight:700}.smbt small{font-size:12px;color:#6b7891}",
".smch{color:#9aa6bb;font-size:22px;line-height:1}",
"html.nt .smn.smone{background:rgba(20,20,32,.72);border-color:rgba(255,255,255,.12)}html.nt .smbd{color:#f5f5f7}html.nt .smbt small{color:#a9b2c4}",
".smh{display:flex;align-items:center;justify-content:space-between;min-height:28px}",
".smn .son i{background:var(--a);box-shadow:none}",
".smn1{font-size:22px;font-weight:600;margin:10px 0 6px;letter-spacing:.01em;text-wrap:balance}.smn1 small{font-size:13px;font-weight:500;opacity:.6;margin-left:8px}",
".smp{margin:0 0 4px;font-size:14px;line-height:1.7;opacity:.85}",
".smb{margin-top:12px;width:100%;min-height:48px;border:0;border-radius:99px;background:#1d1d1f;color:#fff!important;font-size:15px!important;font-weight:600;line-height:1.2;font-family:inherit;cursor:pointer}html.nt .smb{background:#f5f5f7;color:#1d1d1f!important}",
".smx{border:1px solid rgba(127,127,140,.35);background:transparent;color:inherit;border-radius:99px;font:500 12px/1 inherit;font-family:inherit;padding:8px 12px;min-height:32px;cursor:pointer}",
".sms{margin-top:12px;padding-top:10px;border-top:1px solid rgba(127,127,140,.2)}",
".smt{display:flex;align-items:center;gap:8px;margin:0 0 4px;font-size:12px;font-weight:600;letter-spacing:.04em}.smt i{width:8px;height:8px;border-radius:9px;background:var(--a)}.smt small{font-weight:500;opacity:.82;margin-left:auto}",
".smr,.smf{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:48px;padding:6px 0;color:inherit!important;text-decoration:none}",
".smr span,.smf span{min-width:0;display:flex;flex-direction:column;gap:2px}.smr b{font-size:15px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.smr small,.smf small{font-size:12px;opacity:.65;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}",
".smr svg,.smf svg{flex:none;width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;opacity:.45}",
".smr+.smr{border-top:1px solid rgba(127,127,140,.12)}",
".smf{margin-top:10px;padding:10px 14px;border-radius:16px;background:rgba(127,127,140,.1);font-size:14px;font-weight:600}",
".smq{width:100%;box-sizing:border-box;min-height:46px;margin:6px 0 10px;padding:0 16px;border-radius:14px;border:1px solid rgba(127,127,140,.3);background:rgba(255,255,255,.9);color:#1d1d1f;font-size:16px;font-family:inherit}html.nt .smq{background:rgba(0,0,0,.35);color:#f5f5f7}",
".smc{display:flex;gap:6px;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}.smc::-webkit-scrollbar{display:none}",
".smc button{flex:none;min-height:36px;padding:0 14px;border-radius:99px;border:1px solid rgba(127,127,140,.3);background:transparent;color:inherit;font:500 13px/1 inherit;font-family:inherit;cursor:pointer}.smc button[aria-selected=true]{background:#1d1d1f;color:#fff;border-color:#1d1d1f}html.nt .smc button[aria-selected=true]{background:#f5f5f7;color:#1d1d1f}",
".smg{display:grid;grid-template-columns:repeat(auto-fill,minmax(104px,1fr));gap:6px;margin-top:10px;max-height:300px;overflow-y:auto;overscroll-behavior:contain}",
".smg button{min-height:44px;padding:6px 8px;border-radius:12px;border:1px solid rgba(127,127,140,.22);background:rgba(127,127,140,.06);color:inherit;font:500 13px/1.3 inherit;font-family:inherit;cursor:pointer;display:flex;flex-direction:column;align-items:center;justify-content:center}.smg button small{font-size:11px;opacity:.6}.smg .smp{grid-column:1/-1}",
"@media (min-width:1000px){.smn{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:28px;padding:22px 26px}.smn>.smh,.smn>.smn1,.smn>.smp,.smn>.smb,.smn>.smq,.smn>.smc,.smn>.smg,.smn>.smf{grid-column:1/-1}.smn>.smb{max-width:320px}.smn>.smf{max-width:420px}}",

/* 12/1 開店閉店の一覧：頭は「これから/開いた/閉まる」の1段だけ。府県と種類は1つのボタンの中に。同じ日に何店も開く札の長い店の一覧は1件のページだけに */
"html.sora #bar.kf #seg{display:none!important}",
"html.sora .kfb{font-size:0!important}html.sora .kfb::after{content:'府県・種類で絞る';font-size:13px}",
"html.sora .lr .hk1{display:none}",
/* 12/1 一覧の字の後ろに景色（紅葉の木など）が透けて読みにくかった → 一覧は白い板の上に */
"html.sora .lrs{background:rgba(255,255,255,.95);border-radius:20px;padding:0 14px;position:relative;z-index:1}",
"html.sora.nt .lrs{background:rgba(16,16,26,.93)}"
].join("\n");
/* 12/9 できあがったら1回だけ出す（shin.js の __sorv）。表紙は扉が入ってから */
function rv(){if(K==="top"&&!D.querySelector(".sodr"))return;try{window.__sorv&&window.__sorv()}catch(e){}}
/* 12/25 保存のボタンと「この近く」が、開くたびに出たり出なかったりした（8回に3回）：doc.js が本文を組み直す前に付けると一緒に消える → 本文ができてから（DOMContentLoaded の後）付ける */
function sbs(){var f=function(){try{savebtn()}catch(e){}try{near()}catch(e){}},n=(window.performance&&performance.getEntriesByType&&performance.getEntriesByType("navigation")[0])||{};if(D.readyState==="interactive"&&!n.domContentLoadedEventStart)D.addEventListener("DOMContentLoaded",f);else f()}
function all(){strip();home();doors();rv();sbs();/* 中身（扉）を先に出して、空は手が空いた時に */(window.requestIdleCallback||function(f){setTimeout(f,60)})(paint,{timeout:350});var M=D.getElementById("main");if(M&&K==="top")new MutationObserver(function(){if(!D.querySelector(".sodr"))doors()}).observe(M,{childList:true})}
if(D.readyState==="loading")D.addEventListener("DOMContentLoaded",all);else all();
/* 昼夜を切り替えたら描き直す */
var NT=H.classList.contains("nt");new MutationObserver(function(){var n=H.classList.contains("nt");if(n===NT)return;NT=n;setCol();paint()}).observe(H,{attributes:true,attributeFilter:["class"]});
/* 空は文字より遅く動く（遠くの物はゆっくり） */
/* 12/1 owner「この変なのは直せよ」：府県の帯の地が空を横一線で切っていた・札が重なっていた → 帯は貼り付くまで透かす */
var pq=0;function stk(){[].forEach.call(D.querySelectorAll(".bar.m2b"),function(b){var t=b._st!=null?b._st:(b._st=parseFloat(getComputedStyle(b).top)||0);b.classList.toggle("sostk",b.getBoundingClientRect().top<=t+1&&scrollY>40)})}
/* 12/4 owner「下に下ろす時の背景スムーズじゃないの嫌」：空を JS で毎コマ動かしていたので、指の速さに遅れてガタついた（iPhone はスクロール中の JS が遅れる）。→ 空の遅い動きはブラウザ自身のスクロール連動（animation-timeline）に任せ、使えない端末では空は文字と一緒に動く（ガタつかない）。JS は帯の透かしだけ */var STT=null;addEventListener("scroll",function(){if(pq||!box)return;pq=1;requestAnimationFrame(function(){pq=0;stk()})},{passive:true});css.textContent+="\n@supports (animation-timeline:scroll()){@keyframes soPx{from{transform:translate3d(0,0,0)}to{transform:translate3d(0,540px,0)}}#sora{animation:soPx linear both;animation-timeline:scroll(root);animation-range:0 1200px}}@media (prefers-reduced-motion:reduce){#sora{animation:none!important}}";
var rz;addEventListener("resize",function(){clearTimeout(rz);rz=setTimeout(function(){if(innerWidth!==W0)paint()},250)});
if(RM)css.textContent+="\n#sora canvas.cl{animation:none}";
})();
/* 12/19 動き比べ（tn_ab5・?mr=1/0）。B は html.mr。19時に B の中身を控えめ版から「未来的な形 第2版」へ替えた（owner 18:51「工夫できて無さすぎ・変わんないじゃん」→ 手本 README-mirai2.md）：
   計器の日付ときょうの件数（doors が組む）・押すと周りがぼける検索と候補・液体のタブ・指で回す3Dの帯・2×2の光る分野の板・触った所から光・下の段は1回だけ奥から浮かぶ・下メニューの光る線。
   12/26 に「1件ページへ進んだ押し÷表示」で比べる（kurabe.json「動き比べ」）。動かない設定の人は B でも動かさない */
/* 組は doors（1画面目を組む）からも先に聞くので関数にする（1回だけ決める） */
function AB5(){if(window.__a5v)return window.__a5v;var a5;try{a5="1";/* 12/20 18:57 owner「全員に出しなよ・ただの運・比べになってない」→ 動き比べをやめ、新しい形（B）を全員に。前の形は ?mr=0 だけ */var q=/[?&]mr=([01])/.exec(location.search);if(q){a5=q[1];try{sessionStorage.setItem("tn_mr",a5)}catch(_){}}else{var sm=sessionStorage.getItem("tn_mr");if(sm==="0"||sm==="1")a5=sm}}catch(e){a5="1"}
  var rm=window.matchMedia&&matchMedia("(prefers-reduced-motion:reduce)").matches;if(a5==="1"&&!rm)document.documentElement.classList.add("mr");return window.__a5v=a5}
(function(){var D=document,H=D.documentElement;var a5=AB5();
  var RMm=window.matchMedia&&matchMedia("(prefers-reduced-motion:reduce)").matches;
  /* 12/26 終わった比べ（12/20 に全員へ）の数はもう送らない＝関東の1日100の枠を「人」に使う */
  if(a5!=="1"||RMm)return;H.classList.add("mr");
  var $=function(q,r){return (r||D).querySelector(q)},$$=function(q,r){return [].slice.call((r||D).querySelectorAll(q))};
  function count(el,to,ms){var t0=0,f=function(ts){if(!t0)t0=ts;var p=Math.min(1,(ts-t0)/ms),e=1-Math.pow(1-p,3);el.textContent=Math.round(to*e).toLocaleString("ja-JP");if(p<1)requestAnimationFrame(f)};requestAnimationFrame(f)}
  function init(){var R0=$(".sodr");if(!R0||R0.dataset.k5)return !!R0;R0.dataset.k5=1;
    /* 1. 計器：きょうの件数を開いた時に1回だけ数え上げ */
    var lb=$(".k5live b");if(lb)setTimeout(function(){count(lb,+lb.dataset.to||0,1100)},350);
    /* 2. 検索：押すと後ろの膜がぼけて候補が浮かぶ・膜を押すと閉じる・字を打つまで結果箱は出さない */
    var sq=$("#sq"),vl=$(".k5veil");if(sq&&vl){var inp=$("input",sq);
      inp.addEventListener("focus",function(){H.classList.add("k5s")});inp.addEventListener("input",function(){H.classList.toggle("k5typ",!!inp.value)});
      /* 12/20 19時 手本C：外（ぼけた所）を押しても閉じず、ぼけが残った → 外を押す・下へ引く・戻る・Esc で必ず閉じる */
      var k5c=function(){if(!H.classList.contains("k5s"))return;H.classList.remove("k5s","k5typ");inp.blur();var r=$(".sqr",sq);if(r)r.hidden=true;if(history.state&&history.state.k5)history.back()};
      inp.addEventListener("focus",function(){if(!(history.state&&history.state.k5))try{history.pushState({k5:1},"")}catch(_){}});
      addEventListener("popstate",function(){if(H.classList.contains("k5s")){H.classList.remove("k5s","k5typ");inp.blur();var r=$(".sqr",sq);if(r)r.hidden=true}});
      D.addEventListener("pointerdown",function(e){if(H.classList.contains("k5s")&&!sq.contains(e.target))k5c()},true);
      var k5y=null;D.addEventListener("touchstart",function(e){k5y=H.classList.contains("k5s")&&!sq.contains(e.target)?e.touches[0].clientY:null},{passive:true});D.addEventListener("touchmove",function(e){if(k5y!=null&&e.touches[0].clientY-k5y>40){k5y=null;k5c()}},{passive:true});
      inp.addEventListener("keydown",function(e){if(e.key==="Escape")k5c()});
      vl.addEventListener("click",k5c);
      sq.addEventListener("click",function(e){var a=e.target.closest(".k5sug a[data-q]");if(!a)return;e.preventDefault();inp.value=a.dataset.q;H.classList.add("k5typ");inp.dispatchEvent(new Event("input",{bubbles:true}))})}
    /* 3. タブ：液体の玉が押した所へすべる（位置は offsetLeft で測る） */
    var tb=$("#san .satb");if(tb){var bl=D.createElement("i");bl.className="k5blob";bl.setAttribute("aria-hidden","true");tb.insertBefore(bl,tb.firstChild);
      var mv=function(an){var o=$("button.on",tb)||$("button",tb);if(!o)return;bl.style.width=o.offsetWidth+"px";bl.style.transform="translateX("+o.offsetLeft+"px)";if(an){bl.classList.remove("k5mv");void bl.offsetWidth;bl.classList.add("k5mv")}};
      mv();setTimeout(mv,300);addEventListener("resize",function(){mv()});tb.addEventListener("click",function(e){if(e.target.closest("button[data-t]"))setTimeout(function(){mv(1)},0)})}
    /* 4. きょうの催し＝指で回す3Dの帯（真ん中は正面・両側は奥へ傾いて暗く・写真は少し逆に動く） */
    var sal=$("#san .sal"),dots=null,raf=0;
    function fx(){raf=0;if(!sal)return;var cx=sal.scrollLeft+sal.clientWidth/2,cs=$$(".sac,.sam",sal).filter(function(e){return e.parentNode===sal}),best=0,bd=9;
      /* 12/20 20:35 owner「重たい・スムーズにスライド感ない」：動かすたびに全カードへ 3D を書いていた → 書かない（今のカードの点だけ） */cs.forEach(function(c,i){var a=Math.abs((c.offsetLeft+c.offsetWidth/2-cx)/c.offsetWidth);if(a<bd){bd=a;best=i}});
      if(dots)$$("i",dots).forEach(function(e,i){e.classList.toggle("on",i===best)})}
    function prep(){/* 12/20 手本G：PC は5枚を横に並べる（真ん中寄せの余白を付けない） */if(matchMedia("(min-width:900px)").matches){sal.style.removeProperty("padding-left");sal.style.removeProperty("padding-right");return}var c0=$(".sac",sal);if(c0){var pd=Math.max(0,(sal.clientWidth-c0.offsetWidth)/2)+"px";sal.style.setProperty("padding-left",pd,"important");sal.style.setProperty("padding-right",pd,"important")}
      $$(".sac",sal).forEach(function(c){var k=$(".sakd",c);if(k&&k.parentNode!==c)c.insertBefore(k,c.firstChild)});
      if(!dots){dots=D.createElement("div");dots.className="k5dots";dots.setAttribute("aria-hidden","true");sal.parentNode.insertBefore(dots,sal.nextSibling)}
      dots.innerHTML=new Array($$(".sac,.sam",sal).length+1).join("<i></i>");fx()}
    if(sal){sal.addEventListener("scroll",function(){if(!raf)raf=requestAnimationFrame(fx)},{passive:true});prep();addEventListener("resize",prep);
      new MutationObserver(function(){sal.scrollLeft=0;prep();sal.classList.remove("k5in");void sal.offsetWidth;sal.classList.add("k5in");
        $$(".sac",sal).forEach(function(c,i){c.style.animationDelay=(i*.06)+"s"});setTimeout(function(){sal.classList.remove("k5in");fx()},900)}).observe(sal,{childList:true})}
    /* 5. 分野の件数は最初から本当の数を出す（12/24：見えるまで「0件」と書かれていて、低い画面では0のまま残った） */
    /* 7.（12/20 owner「下にスクロールすると浮かび上がる演出はいらない」＝11/21 と同じ決まり → 外した。段は最初から完成の形） */
    /* 8. 下のメニュー：今いるページの下に光る短い線 */
    var nv=$("#nav"),cu=nv&&$("a.cur",nv);if(cu&&!$(".k5ind",nv)){var ind=D.createElement("i");ind.className="k5ind";ind.setAttribute("aria-hidden","true");nv.appendChild(ind);ind.style.transform="translateX("+(cu.offsetLeft+cu.offsetWidth/2-11)+"px)"}
    /* 9.（19:20 改善）おかいものの板は「83種類」だけ・「いま見頃」「もうすぐ開く」の写真の列は横に回すと先の物が少し奥へ傾く・わたしの街の帯はタブで開く */
    function late(){var ka=$(".sods .nxka .sol>span")||$('.sods a[href="/okaimono"] .sol>span');if(ka&&!ka.dataset.k5){var kb=$("b",ka);if(kb){ka.dataset.k5=1;ka.textContent="";ka.appendChild(kb);ka.appendChild(D.createTextNode("種類"))}}
      $$(".nxmgg").forEach(function(row){if(row.dataset.k5)return;row.dataset.k5=1;var rq=0,f=function(){rq=0;var L=row.scrollLeft,Wd=row.clientWidth||1;[].forEach.call(row.children,function(c){var x=(c.offsetLeft-row.offsetLeft-L)/Wd,a=Math.max(0,Math.min(1,x-.35));/* 12/20 owner「重たい」：下の列の回転もやめた */void a})};
        row.addEventListener("scroll",function(){if(!rq)rq=requestAnimationFrame(f)},{passive:true});f()})}
    late();setTimeout(late,1500);setTimeout(late,4000);
    if(tb)tb.addEventListener("click",function(e){var bt=e.target.closest("button[data-t]");if(bt&&bt.dataset.t==="me")H.classList.add("k5me")},true);
    return true}
  /* 6. カード・板を押すと指の所から光の輪 */
  D.addEventListener("pointerdown",function(e){var c=e.target.closest&&e.target.closest(".sac,.sod,.k3pc,.sam");if(!c)return;var r=c.getBoundingClientRect(),s=D.createElement("span");s.className="k5rip";s.style.left=(e.clientX-r.left)+"px";s.style.top=(e.clientY-r.top)+"px";
    if(getComputedStyle(c).position==="static")c.style.position="relative";c.appendChild(s);setTimeout(function(){s.remove()},650)},{passive:true});
  /* cover2.js が sora.js より後に動くと #main が組み直されて .sodr が新しくなる → 15秒は見張り、新しい .sodr にも付け直す */
  init();var mo=new MutationObserver(function(){init()});mo.observe(D.body,{childList:true,subtree:true});setTimeout(function(){mo.disconnect()},15000);
})();
