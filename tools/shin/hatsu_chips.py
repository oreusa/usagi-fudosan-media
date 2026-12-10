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
