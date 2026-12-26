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
