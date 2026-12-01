/* 12/1 owner「4分野ごっちゃ・初見は戻り方も分からない・死ぬほどお洒落に幻想的に」→ 見本 ?mihon=4（この端末で覚える・?mihon=0 で外す）
   4冊のノート：おでかけ＝夕焼け・家と土地＝朝の青空・おかいもの＝木もれ日・開店閉店＝藤色の黄昏。ノートごとの本物の空（雲は流れる）＋色＋「いまここ」＋下のバーに「ホーム」。
   夜は今の星空（shin.js stars）の下に、そのノートの色の大気の光をにじませるだけ。関東 akari site/shin/sora.js は写し（片方を直したら必ずもう片方へ） */
(function(){
var D=document,H=D.documentElement;
if(window.__sora)return;window.__sora=1;
var P0=location.pathname.replace(/\.html$/,"").replace(/^\/shin(?=\/)/,"");
var K=/^\/?$|^\/cover\d?$/.test(P0)?"top":/^\/(okaimono|nesage|otoku|furusato|kau|kaimawari|tanka|hatsuuri)/.test(P0)?"ka":/^\/(o\/|odekake|illumination|koyo|ima|tomari|hatsumode|christmas|toshikoshi)/.test(P0)?"od":/^\/kaiten/.test(P0)?"kt":/^\/(nenmatsu|machi|jikka|kaitai|chika|uru|ikura|moushikomi|gyosha|sagasu|shindan|akiya|fudosan|ranking|ie\b)/.test(P0)?"ie":"top";
var NM={od:"おでかけ",ie:"家と土地",ka:"おかいもの",kt:"開店閉店"};
var COL={od:["#E0613A","#FF9D73"],ie:["#2F66D9","#7FA6FF"],ka:["#14936F","#5ED3AE"],kt:["#8656D9","#B892FF"],top:["#8656D9","#B892FF"]};
var LIST={od:"/odekake",ie:"/fudosan-list",ka:"/okaimono",kt:"/kaiten"};
var deep=/^\/(o|kaiten)\/./.test(P0);
var PAL={
 top:{st:[[0,'#5D7BC4'],[.32,'#9C9BD8'],[.58,'#E9B4C1'],[.8,'#FFD2B0'],[1,'#FFF3E6']],sun:[.8,.98,'#FFE7BF',.55],cl:['#FFFFFF','#FFC9B4','#A99BC9'],cov:.5,band:[.25,.85],haze:'#FFE9D6',n:'#6B4FA8'},
 od:{st:[[0,'#6F86C9'],[.3,'#B29FD3'],[.55,'#F2A99A'],[.78,'#FFC58E'],[1,'#FFEBD0']],sun:[.74,1.02,'#FFD98F',.75],cl:['#FFF1DE','#FFB58A','#A27FA8'],cov:.48,band:[.3,.9],haze:'#FFE0BD',n:'#FF8A5B'},
 ie:{st:[[0,'#3F6FCF'],[.35,'#6F9AE4'],[.7,'#B6D0F4'],[1,'#EEF4FD']],sun:[.16,.08,'#FFFFFF',.6],cl:['#FFFFFF','#F4F8FF','#9FB6DD'],cov:.56,band:[.05,.6],cirrus:1,haze:'#F3F7FF',n:'#4F7DFF'},
 ka:{st:[[0,'#78C4BE'],[.38,'#B6E0CF'],[.72,'#E6F3D2'],[1,'#FBFBEE']],sun:[.84,.06,'#FFF6CC',.9],cl:['#FFFFF4','#F9F4D2','#A9CFC2'],cov:.62,band:[0,.5],rays:1,haze:'#F7F9E4',n:'#2FBF93'},
 kt:{st:[[0,'#8C7BCB'],[.33,'#B59AD6'],[.6,'#E3AACB'],[.82,'#F8C5C3'],[1,'#FFE8DE']],sun:[.28,1.04,'#FFD1BC',.7],cl:['#FFE3EA','#F5A9C2','#7D6BB0'],cov:.5,band:[.3,.88],haze:'#FFE1DC',n:'#9A6BFF'}
};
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
"#sora{position:absolute;left:0;right:0;top:0;z-index:0;pointer-events:none;overflow:hidden;will-change:transform;-webkit-mask-image:linear-gradient(180deg,#000 0,#000 52%,transparent 100%);mask-image:linear-gradient(180deg,#000 0,#000 52%,transparent 100%)}",
"#sora canvas{position:absolute;left:0;top:0;width:100%;height:100%}",
"#sora canvas.cl{width:200%;animation:sora-drift 300s linear infinite}",
"@keyframes sora-drift{to{transform:translate3d(-50%,0,0)}}",
"html.sora{--glow:var(--sora)}",
"html.sora header.top .brand b,html.sora .lt,html.sora h1{text-shadow:0 0 18px var(--sora-halo)}",
"html.sora{--sora-halo:rgba(255,255,255,.75)}html.sora.nt{--sora-halo:rgba(0,0,10,.6)}",
".soh{display:flex;align-items:center;gap:8px;margin:6px 0 0;position:relative;z-index:2}",
".soh a,.soh span{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 14px;border-radius:99px;font-size:13px;font-weight:500;text-decoration:none}",
".soh .sb{padding-left:10px;background:var(--card,rgba(255,255,255,.8));border:1px solid rgba(29,29,31,.1);color:inherit;-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px)}",
"html.nt .soh .sb{background:rgba(22,22,34,.62);border-color:rgba(255,255,255,.12)}",
".soh .sb svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}",
".soh .st{font-weight:600;color:var(--sora);background:#fff;border:1px solid color-mix(in oklab,var(--sora) 30%,transparent)}",
"html.nt .soh .st{background:#17161f}",
".soh .st i{width:7px;height:7px;border-radius:9px;background:var(--sora);box-shadow:0 0 10px var(--sora)}",
".soh .sx{margin-left:auto;padding:0 4px;font-size:12.5px;opacity:.8;text-decoration:underline;text-underline-offset:3px;color:inherit}",
".soh>*{margin:0!important;flex:none}",
"html.sora .bar.m2b{background:transparent!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important;box-shadow:none!important;transition:background .25s}",
"html.sora .bar.m2b.sostk{background:rgba(247,246,250,.72)!important;-webkit-backdrop-filter:blur(16px) saturate(1.4)!important;backdrop-filter:blur(16px) saturate(1.4)!important}",
"html.sora.nt .bar.m2b.sostk{background:rgba(10,12,24,.72)!important}",
"html.sora .bar.m2b .seg{background:rgba(255,255,255,.55)!important;-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}",
"html.sora.nt .bar.m2b .seg{background:rgba(22,22,34,.55)!important}",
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
function home(){var nv=D.getElementById("nav");if(!nv||nv.querySelector(".soho"))return;var a=D.createElement("a");a.href="/";a.className="soho"+(K==="top"?" cur":"");
  a.innerHTML='<svg viewBox="0 0 24 24"><path d="M3 11.5 12 4l9 7.5"/><path d="M5.5 10v9.5h13V10"/></svg><span>ホーム</span>';nv.insertBefore(a,nv.firstChild)}

/* 空 */
var box,W0=0;
function paint(){var w=innerWidth,h=Math.min(Math.max(innerHeight*.82,560),760),d=Math.min(devicePixelRatio||1,1.5),nt=H.classList.contains("nt"),P=PAL[K];
  if(!box){box=D.createElement("div");box.id="sora";box.setAttribute("aria-hidden","true");D.body.insertBefore(box,D.body.firstChild)}
  box.innerHTML="";box.style.height=h+"px";W0=w;
  var b=cv(),x=size(b,w,h,d);box.appendChild(b);
  if(nt){/* 夜：今の星空はそのまま。地平にノートの色の大気の光だけ */
    var g=x.createRadialGradient(w*.5,h*1.1,0,w*.5,h*1.1,h*.95);g.addColorStop(0,rgba(P.n,.3));g.addColorStop(1,rgba(P.n,0));x.fillStyle=g;x.fillRect(0,0,w,h);return}
  var gr=x.createLinearGradient(0,0,0,h);P.st.forEach(function(s){gr.addColorStop(s[0],s[1])});x.fillStyle=gr;x.fillRect(0,0,w,h);
  bloom(x,w,h,P.sun,1);if(P.rays)rays(x,w,h,P.sun);
  var c=cv("cl"),xc=size(c,w*2,h,d),cl=clouds(P,w,h,{top:1.3,od:3.1,ie:7.7,ka:5.2,kt:9.4}[K]);xc.filter="blur(1.2px)";xc.drawImage(cl,0,0,w,h);xc.drawImage(cl,w-.5,0,w+.5,h);box.appendChild(c);
  var o=cv(),xo=size(o,w,h,d);bloom(xo,w,h,P.sun,.45);var hz=xo.createLinearGradient(0,h*.66,0,h);hz.addColorStop(0,rgba(P.haze,0));hz.addColorStop(1,rgba(P.haze,.75));xo.fillStyle=hz;xo.fillRect(0,0,w,h);box.appendChild(o)}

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
  else if(s==="ka"){for(var i=0;i<26;i++){var px=rnd()*W*.6,py=rnd()*H*.5,rr=14+rnd()*34;x.save();x.filter="blur(7px)";x.translate(px,py);x.rotate(rnd()*6);x.scale(1,.45);x.fillStyle="rgba(8,40,30,"+(.08+rnd()*.12)+")";x.beginPath();x.arc(0,0,rr,0,7);x.fill();x.restore()}
    for(i=0;i<14;i++){px=W*.45+rnd()*W*.55;py=rnd()*H*.8;rr=.5+rnd()*1.1;var mg=x.createRadialGradient(px,py,0,px,py,rr*4);mg.addColorStop(0,"rgba(255,252,220,.85)");mg.addColorStop(1,"rgba(255,252,220,0)");x.fillStyle=mg;x.beginPath();x.arc(px,py,rr*4,0,7);x.fill()}}
  else{var cx=W*.78,tp=H*.2,gw=52,gh=H*.66,gg=x.createLinearGradient(0,tp,0,tp+gh);gg.addColorStop(0,"rgba(255,236,226,.15)");gg.addColorStop(1,"rgba(255,236,226,.85)");x.save();x.globalCompositeOperation="screen";
    var sp=x.createRadialGradient(cx,tp+gh,0,cx,tp+gh,W*.6);sp.addColorStop(0,"rgba(255,214,200,.6)");sp.addColorStop(1,"rgba(255,214,200,0)");x.fillStyle=sp;x.fillRect(0,0,W,H);
    x.shadowColor="rgba(255,214,226,.95)";x.shadowBlur=34;x.fillStyle=gg;x.beginPath();x.moveTo(cx-gw/2,tp+gw/2);x.arc(cx,tp+gw/2,gw/2,Math.PI,0);x.lineTo(cx+gw/2,tp+gh);x.lineTo(cx-gw/2,tp+gh);x.fill();x.shadowBlur=0;
    x.fillStyle="rgba(255,226,214,.25)";x.beginPath();x.moveTo(cx-gw/2,tp+gh);x.lineTo(cx+gw/2,tp+gh);x.lineTo(cx+gw*2.2,H);x.lineTo(cx-gw*2.2,H);x.fill();x.restore();
    for(i=0;i<36;i++){x.fillStyle="rgba(255,235,245,"+(.25+rnd()*.6)+")";x.beginPath();x.arc(cx-90+rnd()*180,tp+rnd()*(H-tp),.4+rnd()*1.4,0,7);x.fill()}}}
function doors(){var S_=window.SHIN,M=D.getElementById("main");if(K!=="top"||!S_||!M||!S_.data||!S_.data.od||!S_.data.ie||!S_.data.kau||!S_.data.kai||D.querySelector(".sodr"))return;
  var d=S_.data,rn=(S_.reg&&S_.reg.n)||"関西",ph=(d.od.ph||[])[0],AR='<svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
   wd=["SUN","MON","TUE","WED","THU","FRI","SAT"],t=new Date(),dt=wd[t.getDay()]+" "+(t.getMonth()+1)+"."+t.getDate()+" — "+(rn==="関西"?"KANSAI":"KANTO");
  function door(k,en,ttl,line,live,href,bg){return '<a class="sod" href="'+href+'" style="--a:'+COL[k][0]+'">'+bg+'<i class="sog"></i><span class="son"><i></i>'+en+'</span><h3>'+ttl+'</h3><p>'+line+'</p><span class="sol"><span>'+live+'</span><span class="sga">'+AR+'</span></span></a>'}
  var h='<section class="sodr"><p class="soe">'+dt+'</p><h1 class="vh" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">'+S_.reg.brand+'</h1><div class="sods">'+
   door("od","ODEKAKE","おでかけ","いま開催中のイベントを、写真と日付で探す","<b>"+d.od.n+"</b>件 開催中","/odekake",ph?'<img class="sop" src="'+(ph.im.indexOf("/")>=0?ph.im:"/assets/ph/"+ph.im)+'" alt="" fetchpriority="high">':'')+
   door("ie","HOME &amp; LAND","家と土地","自分の街の家と土地が、いくらか分かる",rn+" <b>"+d.ie.n+"</b>の街","/fudosan-list",'<canvas data-s="ie"></canvas>')+
   door("ka","SHOPPING","おかいもの","水・お米・洗剤を、いちばん安い店で買う","<b>"+d.kau.n+"</b>種類 ・ 楽天 Yahoo! Amazon","/okaimono",'<canvas data-s="ka"></canvas>')+
   door("kt","NEW SHOPS","開店閉店","近くに来るお店と、閉まるお店","これから <b>"+d.kai.n+"</b>店","/kaiten",'<canvas data-s="kt"></canvas>')+
   '</div><div class="sohi"><b>はじめての方へ</b><br>'+S_.reg.brand+' は、'+rn+'のくらしを4冊のノートにまとめたサイトです。ノートごとに空の色が決まっています。迷ったら、下のバーの「ホーム」でいつでもここに戻れます。</div></section>';
  M.insertBefore(D.createRange().createContextualFragment(h),M.firstChild);H.classList.add("sotop");
  [].forEach.call(D.querySelectorAll(".sod canvas"),doorSky);
  D.addEventListener("pointerdown",function(e){var o=e.target.closest&&e.target.closest(".sod");if(!o)return;var r=o.getBoundingClientRect();o.style.setProperty("--mx",(e.clientX-r.left)+"px");o.style.setProperty("--my",(e.clientY-r.top)+"px");o.classList.add("lit");setTimeout(function(){o.classList.remove("lit")},420)})}
css.textContent+="\n"+[
"html.sotop #main>*:not(.sodr):not(.ix){display:none}",
".sodr{position:relative;z-index:2;padding:0 16px;max-width:560px;margin:0 auto}",
".soe{font:500 11px/1 Inter,system-ui,sans-serif;letter-spacing:.24em;margin:22px 0 10px;opacity:.75}",
".soh1{font-weight:600;font-size:clamp(24px,7vw,30px);line-height:1.25;margin:0;text-shadow:0 0 18px var(--sora-halo)}",
".sold{margin:10px 0 0;font-size:14px;opacity:.85;text-shadow:0 0 14px var(--sora-halo)}",
".sods{display:grid;gap:14px;margin-top:22px}",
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
".sohi{margin:18px 0 8px;padding:14px 16px;border-radius:16px;background:rgba(255,255,255,.78);border:1px solid rgba(29,29,31,.1);font-size:13px;line-height:1.7}",
"html.nt .sohi{background:rgba(22,22,34,.62);border-color:rgba(255,255,255,.12)}"
].join("\n");
function all(){strip();home();paint();doors();var M=D.getElementById("main");if(M&&K==="top")new MutationObserver(function(){if(!D.querySelector(".sodr"))doors()}).observe(M,{childList:true})}
if(D.readyState==="loading")D.addEventListener("DOMContentLoaded",all);else all();
/* 昼夜を切り替えたら描き直す */
var NT=H.classList.contains("nt");new MutationObserver(function(){var n=H.classList.contains("nt");if(n===NT)return;NT=n;setCol();paint()}).observe(H,{attributes:true,attributeFilter:["class"]});
/* 空は文字より遅く動く（遠くの物はゆっくり） */
/* 12/1 owner「この変なのは直せよ」：府県の帯の地が空を横一線で切っていた・札が重なっていた → 帯は貼り付くまで透かす */
var pq=0;function stk(){[].forEach.call(D.querySelectorAll(".bar.m2b"),function(b){var t=parseFloat(getComputedStyle(b).top)||0;b.classList.toggle("sostk",b.getBoundingClientRect().top<=t+1&&scrollY>40)})}
addEventListener("scroll",function(){if(pq||!box)return;pq=1;requestAnimationFrame(function(){pq=0;box.style.transform="translate3d(0,"+(Math.min(scrollY,1200)*.45)+"px,0)";stk()})},{passive:true});
var rz;addEventListener("resize",function(){clearTimeout(rz);rz=setTimeout(function(){if(innerWidth!==W0)paint()},250)});
if(matchMedia("(prefers-reduced-motion: reduce)").matches)css.textContent+="\n#sora canvas.cl{animation:none}";
})();
