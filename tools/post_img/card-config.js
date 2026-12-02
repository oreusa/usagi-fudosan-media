// 関西 TOWN NOTE の表紙の絵の設定（card.js が読む）
const path=require('path');const R=path.join(__dirname,'..','..');
// night：（12/2〜は20時より後の枠も夜）夜9時の枠（n7 ひと駅しらべ・x21）は星空の形（11/20 オーナーOKの見本どおり）
module.exports={name:'KANSAI TOWN NOTE',night:/-(n7|x21)$/,logo:path.join(R,'tools','brand','logo.png'),brand:'TOWN NOTE',out:path.join(R,'media','post'),base:'https://oreusa.github.io/usagi-fudosan-media/media/post/',
  // 12/2〜 新しいHPの空の形（sora_card.js）：空は HP の sora.js そのもの・日付の行の地域・帯の言葉・時刻を引く予定表・HPのロゴ。look:'kyu' で前の形に戻る
  sora:path.join(R,'links','shin','sora.js'),area:'KANSAI',region:'関西',sched:'schedule',logoDay:path.join(R,'links','assets','logo-s.png'),logoNight:path.join(R,'links','assets','logo-s-night.png'),root:R};
