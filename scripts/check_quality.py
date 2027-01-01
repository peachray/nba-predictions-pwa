#!/usr/bin/env python3
"""資料品質自動檢查：公開 predictions.json 匯出後、push 前必跑。
檢查勝率合計100、必填欄位、賠率格式、風險/信心值域、個人下注欄位不得外洩。
用法：python3 scripts/check_quality.py [data/predictions.json]；全過 exit 0。"""
import json, re, sys, os
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "predictions.json")
d = json.load(open(path, encoding="utf-8"))
errs, warns = [], []
for k in ["edition", "gameDateUs", "updatedAt", "deadlineNote", "games", "bestRankingDetail", "upsetCandidates"]:
    if k not in d: errs.append(f"頂層缺欄位 {k}")
REQ = ["tipoffTaipei","awayTeam","homeTeam","moneylineAway","moneylineHome","marketProbAway","marketProbHome",
       "modelProbAway","modelProbHome","winProbAway","winProbHome","pickTeam","isPass","confidence","risk",
       "reason","playerStatus","edge","ev","detail","awayRecord","homeRecord","awayAvgMargin","homeAvgMargin",
       "awayRecentMargin","homeRecentMargin"]
for i, g in enumerate(d.get("games", [])):
    tag = f"game{i} {g.get('awayTeam')}@{g.get('homeTeam')}"
    for k in REQ:
        if k not in g or g[k] in (None, ""): errs.append(f"{tag} 缺欄位 {k}")
    for a, b in [("marketProbAway","marketProbHome"),("modelProbAway","modelProbHome"),("winProbAway","winProbHome")]:
        if a in g and b in g and abs(g[a] + g[b] - 100) > 0.6: errs.append(f"{tag} {a}+{b}={g[a]+g[b]} != 100")
    for k in ["moneylineAway","moneylineHome"]:
        if k in g and not re.fullmatch(r"[+-]\d+", str(g[k])): errs.append(f"{tag} {k} 格式異常 {g[k]}")
    if g.get("risk") not in ("低","中","高"): errs.append(f"{tag} risk 異常 {g.get('risk')}")
    if g.get("confidence") not in ("高","中","低"): errs.append(f"{tag} confidence 異常 {g.get('confidence')}")
    if g.get("pickTeam") not in (g.get("awayTeam"), g.get("homeTeam")): errs.append(f"{tag} pickTeam 不在對戰隊伍")
    for k in ["myPick","myStake","noBet","result"]:
        if k in g: errs.append(f"{tag} 公開資料含個人欄位 {k}，禁止外洩")
    if g.get("tier") not in (None,"明確推薦","傾向沒把握","完全觀望"): errs.append(f"{tag} tier 異常 {g.get('tier')}")
    u = g.get("upset")
    if u and not all(x in u for x in ("team","odds","prob","ev")): errs.append(f"{tag} upset 欄位不齊")
    if not isinstance(g.get("plainSummary"),str) or len(g["plainSummary"])<80: errs.append(f"{tag} 缺 plainSummary 白話版（每場必填，結論/為什麼/誰上誰不上/風險）")
    if not g.get("defense"): errs.append(f"{tag} 缺 V2.1 攻防欄位 defense（ORtg/DRtg/TOV%/DREB% 賽季/近10，未取得須標示）")
for i, u in enumerate(d.get("upsetCandidates", [])):
    if isinstance(u, str):
        if not u.strip() or "undefined" in u: errs.append(f"upsetCandidates[{i}] 字串異常 {u!r}")
    elif isinstance(u, dict):
        if not all(x in u for x in ("team", "odds", "prob", "ev")): errs.append(f"upsetCandidates[{i}] 欄位不齊 {u}")
    else:
        errs.append(f"upsetCandidates[{i}] 型別異常 {type(u).__name__}（須為字串或含 team/odds/prob/ev 的物件，否則前端顯示 undefined）")
for i, g in enumerate(d.get("games", [])):
    for k in ("marketProbAway","marketProbHome","modelProbAway","modelProbHome","winProbAway","winProbHome"):
        if k in g and not (isinstance(g[k], (int, float)) and 0 <= g[k] <= 100):
            errs.append(f"game{i} {k} 超出 0-100：{g[k]}")

# 三勝率一致性：市場勝率須等於獨贏賠率去水；公開資料不得含讓分欄位；版次須為現行 17:00/23:00
def _imp(o):
    o=int(o); return abs(o)/(abs(o)+100)*100 if o<0 else 100/(o+100)*100
if not any(x in str(d.get("edition","")) for x in ("17:00","23:00")):
    errs.append(f"edition 非現行版次 17:00/23:00：{d.get('edition')}")
for i,g in enumerate(d.get("games",[])):
    for k in ("pickSpread","spreadOdds","spread","spreadAway","spreadHome"):
        if g.get(k) not in (None,""): errs.append(f"game{i} 公開資料含讓分欄位 {k}={g[k]}，純勝負制禁止")
    try:
        ia,ih=_imp(g["moneylineAway"]),_imp(g["moneylineHome"]); devig=ia/(ia+ih)*100
        if abs(devig-g["marketProbAway"])>0.6: errs.append(f"game{i} marketProbAway={g['marketProbAway']} 與去水 {devig:.1f} 不一致")
    except Exception: pass
    pickp=g.get("winProbAway") if g.get("pickTeam")==g.get("awayTeam") else g.get("winProbHome")
    if g.get("tier")=="明確推薦" and (g.get("isPass") or (pickp or 0)<58): errs.append(f"game{i} 明確推薦但 isPass/勝率<58 不一致")
    if g.get("tier") in ("傾向沒把握","完全觀望") and not g.get("isPass"): errs.append(f"game{i} {g.get('tier')} 但 isPass 非 true")
for i, r in enumerate(d.get("bestRankingDetail", [])):
    if not isinstance(r, dict) or not r.get("team") or not isinstance(r.get("winProb"), (int, float)):
        errs.append(f"bestRankingDetail[{i}] 須為含 team/winProb 的物件：{r!r}")
for i, r in enumerate(d.get("bestRanking", [])):
    if not isinstance(r, str): errs.append(f"bestRanking[{i}] 須為字串：{r!r}")
for w in warns: print("WARN", w)
print("\n".join(errs) if errs else f"OK {len(d.get('games',[]))} games, quality check passed")
sys.exit(1 if errs else 0)
