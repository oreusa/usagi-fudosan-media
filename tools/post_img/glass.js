// 投稿の表紙の絵（photo_auto.py・card.js が使う入口）。12/2〜 新しいHPの空の形＝sora_card.js（同じ spec・同じ出来上がり）。
// 前の光とガラスの形は glass-kyu.js（card-config.js の look:'kyu' で戻せる）。
const CFG=require(process.env.CARD_CFG||'./card-config.js');
if(CFG.look==='kyu')require('./glass-kyu.js');else{process.env.SORA_RUN='1';require('./sora_card.js')}
