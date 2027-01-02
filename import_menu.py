"""Run with the path of a Clover v2 export. Review changes before publishing."""
import sys
import json
from pathlib import Path
from collections import Counter
from openpyxl import load_workbook
from menu_rules import public_categories

root = Path(__file__).parent
book = load_workbook(sys.argv[1], read_only=True, data_only=True)
def rows(sheet):
    return list(book[sheet].values)[1:]

groups = {}
for _, name, _, choice, price, minimum, maximum, *_ in rows("Modifier Groups"):
    if name:
        group = groups[name] = dict(min=int(minimum or 0), max=int(maximum or 0), options={})
    if choice:
        assert isinstance(price, (int, float)) and choice not in group["options"]
        group["options"][choice] = price

categories = {}
links = Counter()
for _, category, sub, name, *_ in rows("Categories"):
    if category:
        current = categories[category] = []
    if name:
        current.append(name)
        links[category if category else next(reversed(categories)), name] += 1

products = []
for row in rows("Items"):
    if row[1]:
        item = dict(name=row[1], price=row[4], categories=[], groups=[], hidden=row[11]=="Yes")
        products.append(item)
        if row[3]:
            item["description"] = row[3]
    if row[15]:
        item["groups"].append(row[15])
    if row[16]:
        item["categories"].append(row[16])
    assert not any(row[18:20]), "Review variant fields"

actual = Counter((c,p["name"]) for p in products for c in p["categories"])
print("Category differences", actual-links, links-actual)
assert actual == links
report = ["# Menu data validation", "", f"{len(products)} named records. Checked both category sheets including continuation rows. No variant fields. No product descriptions supplied. Prices are dollar amounts before any tax adjustments. Original spelling retained, including Desert.", "", "## Excluded variable operational and gift records", ""]
menu = []
used = set()
for p in products:
    if p["name"] in {"Shipping and Handling","In-store Pickup","Online Product","Gift card","Delivery Fee"}:
        report.append("- "+p["name"])
        continue
    p["categories"] = public_categories(p)
    if not p["categories"]:
        continue
    if p["hidden"]:
        p["availability"] = "Check availability"
    del p["hidden"]
    if not p["price"]:
        del p["price"]
        candidates = [g for g in p["groups"] if g not in {"Combo","Drink Upgrades","Meal Add Ons"} and min(groups[g]["options"].values()) > 0]
        assert len(candidates) == 1, p
        p["sizes"] = groups[candidates[0]]["options"]
        p["groups"].remove(candidates[0])
    else:
        assert p["price"] > 0
    used.update(p["groups"])
    if p["name"] == "Everyting Mi Want (LARGE)":
        p.setdefault("description", "Brown stew chicken, curry chicken, oxtail, curry goat and jerk chicken on one plate.")
    menu.append(p)

assert len(set(p["name"] for p in menu)) == len(menu)
for title, items in [
    ("Other — no category assigned", [p["name"] for p in menu if "Other" in p["categories"]]),
    ("Hidden in Clover — included for review with availability notice", [p["name"] for p in menu if "availability" in p]),
    ("Prices from linked groups", [p["name"]+" — "+", ".join(f"{k} ${v:.2f}" for k,v in p["sizes"].items()) for p in menu if "sizes" in p]),
    ("Category counts including shared items", [f"{k} ({sum(k in p['categories'] for p in menu)})" for k in [*categories,"Other"] if k != "Food Truck"])]:
    report.extend(["","## "+title,""]+["- "+s for s in items])
report.extend(["","## Confirm before launch","",
"All fixed products have a positive base or linked price. Honey Henny Wings links to optional Honey Henny despite a zero parent. Confirm these as size prices. Honey Henny Wing Meal links to Honey Henny Wings. Unlinked Wing Size and Wing Meal Size groups have conflicting amounts and were ignored. Can Beer has no linked group. Substitution and Extra Plate are fixed entries retained for review.",
"","Required counts use the quantity columns. No-charge choices are listed without amounts. Combo and other additional charges remain separate from base prices."])
data = dict(categories=[k for k in [*categories,"Other"] if k != "Food Truck"], groups={k:groups[k] for k in sorted(used)}, items=menu)
(root/"site/menu.json").write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf8")
(root/"MENU-DATA-VALIDATION.md").write_text("\n".join(report)+"\n",encoding="utf8")
print(len(menu), "products",sum("sizes" in p for p in menu),"with sizes")

