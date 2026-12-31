import re
def chips(tm, tr):
    """初詣カードの上の短い札（公式の文から機械で作る。分からない物は出さない）"""
    a = tm + "、" + tr; out = []
    if re.search(r"終夜|夜通し|24時間|一晩中", a): out.append(("yo", "夜通し参拝"))
    shut = re.search(r"駐車場[^。、]{0,16}(閉鎖|なし|ありません|使え|利用でき|停め|不可|休止)|車で[^。]{0,8}入れません|お車での?ご?来[^。]{0,6}(ご遠慮|お控え)", a)
    if shut and "臨時駐車場" in a: out.append(("np", "臨時駐車場"))
    elif shut: out.append(("np", "駐車場なし"))
    elif re.search(r"駐車場[^。]{0,20}不明", a): pass
    elif re.search(r"満車", a): out.append(("np", "駐車場は満車見込み"))
    elif re.search(r"駐車場", a): out.append(("pk", "駐車場あり"))
    if re.search(r"規制", a): out.append(("kk", "交通規制あり"))
    if re.search(r"公共交通", a): out.append(("dn", "電車・バスで"))
    return out

def shuya(path):
    """12/11 月：大晦日の終夜運転（夜が公式で確かめた行・shuya.tsv）を初詣の一覧の注意書きの下に。行が無ければ何も出さない"""
    import os, html
    if __import__("datetime").datetime.now(__import__("datetime").timezone(__import__("datetime").timedelta(hours=9))).strftime("%Y%m%d%H") >= "2027010106": return ""  # 元日の朝6時で終わった話
    if not os.path.exists(path): return ""
    rs = [l.rstrip("\n").split("\t") for l in open(path, encoding="utf-8") if l.strip()]
    rs = [r for r in rs if len(r) == 4 and not r[2].startswith("未発表")]
    if not rs: return ""
    e = html.escape
    # 12/27：会社が増えると1つの長い文になって読めないので、ある・一部・ない の3つに分ける
    kumi = [("朝まで動く", []), ("一部だけ動く", []), ("朝まで動かない", [])]
    for r in rs:
        k = 0 if r[2].startswith("終夜運転あり") else 1 if r[2].startswith("一部") else 2
        ato = re.sub(r"^(?:終夜運転あり|終夜運転なし|一部|なし)[。]?", "", r[2]).strip()
        kumi[k][1].append(f'<a href="{e(r[3])}" target="_blank" rel="noopener" data-k="初詣｜終夜運転 {e(r[0])}">{e(r[0])}</a>（{e(r[1])}）{" " + e(ato) if ato else ""}')
    return "<br><b>大晦日の夜の電車（各社の公式発表）</b>" + "".join(f"<br><b>{n}</b><br>" + "<br>".join(x) for n, x in kumi if x)
