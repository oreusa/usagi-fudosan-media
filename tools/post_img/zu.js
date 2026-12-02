// 投稿の絵の形 route（路線図）・floor（階）・grid（府県のマス）の入口。12/2〜 新しいHPの空の形＝sora_card.js（同じ spec）。
// 前の形は zu-kyu.js（card-config.js の look:'kyu' で戻せる）。spec の書き方は zu-kyu.js の頭に書いてある。
const CFG=require(process.env.CARD_CFG||'./card-config.js');
if(CFG.look==='kyu')require('./zu-kyu.js');else{process.env.SORA_RUN='1';require('./sora_card.js')}
