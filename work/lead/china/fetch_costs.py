"""What Chinese factories spend their money on, from each maker's own 2025 annual report (public text pages at Sina Finance).
Every report has a cost table: materials, direct labor, factory overhead, as a share of cost. Run: python3 -I work/lead/china/fetch_costs.py <scratch folder>   Prints the table rows; the shares are typed into beat.py from them, each with the page it came from. Add stock codes after the folder to read only those makers."""
import re, sys, os, html, time, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
WHO = {"002705": "small kitchen appliances (Xinbao)", "603600": "office chairs (UE Furniture)", "600690": "big appliances (Haier)", "000921": "big appliances and air conditioners (Hisense)", "000333": "appliances (Midea)", "002444": "hand tools and storage (Great Star)", "603313": "mattresses (Healthcare)", "601966": "tires (Linglong)", "603615": "plastic housewares (Chahua)", "002899": "fitness gear (Impulse)", "603303": "lights (Tospo)", "002249": "motors (Broad-Ocean)", "603221": "vinyl floors (Elegant)", "002348": "toys (Goldlok)", "300979": "shoes (Huali)", "601138": "computers and phones (Foxconn Industrial)", "300126": "power tools (Ken)", "002085": "car wheels (Wanfeng)", "301039": "trailers (CIMC Vehicles)", "603066": "steel racks (Inform)", "603385": "toilets and sinks (Huida)", "600660": "car glass (Fuyao)", "002511": "tissue and paper goods (C&S Paper)", "002571": "drinking glasses and glass kitchenware (Deli Glass)", "600529": "glass bottles (Shandong Pharmaceutical Glass)", "603091": "molded paper plates and bowls (Zhongxin)", "301501": "paper and plastic cups (Hengxin)", "001356": "plastic cups, lids and cutlery, sold to America (Fuling)", "301193": "plastic tableware (Jialian)", "603709": "sofas for export (Zoy Home)", "301061": "power recliners sold to America (HHC)", "603661": "chairs, sofas, panel furniture (Henglin)", "600337": "wood furniture (Markor)", "603187": "freezers (Hiron)", "600336": "freezers and fridges (Aucma)"}
def get(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=30).read().decode("gb18030", "replace")
        except Exception as e: err = e; time.sleep(2 + 3 * k)
    return f"ERR {err}"
def one(code):
    L = get(f"https://money.finance.sina.com.cn/corp/go.php/vCB_Bulletin/stockid/{code}/page_type/ndbg.phtml"); m = [(i, t) for i, t in re.findall(r"vCB_AllBulletinDetail\.php\?stockid=\d+&(?:amp;)?id=(\d+)['\"][^>]*>([^<]+)<", L)]
    pick = [x for x in m if "2025" in x[1] and "摘要" not in x[1] and "英文" not in x[1]] or [x for x in m if "摘要" not in x[1]]
    if not pick: return code, None, (L[:80] if L.startswith("ERR") else f"no list ({len(L)})"), []
    u = f"https://money.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?stockid={code}&id={pick[0][0]}"; t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", get(u)))); open(os.path.join(OUT, code + ".txt"), "w", encoding="utf-8").write(t)
    hits = [t[max(0, q.start() - 25):q.start() + 95] for q in re.finditer(r"(?:直接材料|原材料|材料成本|直接人工|人工成本|人工工资|人工及|制造费用|折旧|能源)[^。]{0,40}?[\d,]{6,}(?:\.\d+)?[^。]{0,12}?\d{1,2}\.\d{1,2}", t)]
    return code, u, pick[0][1], hits
with ThreadPoolExecutor(3) as ex:
    for code, u, title, hits in ex.map(one, sys.argv[2:] or WHO):
        print(f"\n## {code} {WHO[code]} | {title} | {u}")
        for h in hits[:7]: print("   ", h)
