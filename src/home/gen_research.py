#!/usr/bin/env python3
"""Builds the policy register, the investment entry and the checked common questions from the research file.

  python3 scripts/gen_research.py [path/to/policies-and-investments.json]

Reads data/research/policies-and-investments.json (made by the policies research, with its notes beside it) and writes:
  data/policies.json  the register shown under Policies and laws: every technology document with its status and source
  data/faq.json       common questions whose answers were read again at their official sources
and updates data/entries.json: a "stage" on the policies already listed, and the investment under Highlighted.

What stays out, on purpose: entries the research marks "wider" (not about technology), a second copy of a document read
on two sites, the Radio Frequency Policy entry whose status two official pages disagree on, the cancelled 2022 project,
and every answer not confirmed at an official source (paying in India by QR from 1 January is one).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else DATA / "research" / "policies-and-investments.json"
if not SRC.exists():
    SRC = Path("/mnt/project-files/designs/govtech-nepal-homepage/data/research/policies-and-investments.json")
READ_ON = "2026-12-28"  # most of it; an entry read later carries its own date

# research status -> stage key of strings.STAGES
STAGE = {"in_force": "in_force", "approved": "approved", "passed_parliament": "passed", "bill_in_parliament": "bill",
         "lapsed_or_withdrawn": "lapsed", "draft": "draft", "out_for_review": "review", "in_progress": "progress",
         "announced": "announced", "superseded": "superseded"}
GROUP_ORDER = ["laws", "bills", "policies", "drafts", "governance-agenda", "reports", "nta", "nrb", "nrb-foreign-exchange", "nchl", "sebon", "nepse", "cdsc", "nia"]
# Radio Frequency Policy 2069: the ministry's list and the regulator's page disagree.
# From the stock exchange's Downloads list only its bylaws and procedures are listed, not the user manuals and the study report;
# from the clearing house's rules page not the two brand guidelines: none of those is a rule with a status.
SKIP = {"policies-007", "nepse-005", "nepse-006", "nepse-007", "nepse-009", "nepse-010", "nepse-011", "nchl-012", "nchl-014"}
# names the research file cut short; the full name is in its own status note
NAME_FIX = {"nepse-001": "Securities Trading Operation (Fourth Amendment) Bylaws, 2082", "nepse-003": "Securities Trading Operation (Third Amendment) Bylaws, 2079"}
# answers and entries read on 29 Dec 2026; the 13 other bank pages were read on the 28th, as the answer itself says
READ_29 = {"dollar-card-banks", "office-decision-time", "track-application-complaint"}
# questions about government offices stand in a group of their own, before the ones on cards and payments
FAQ_OFFICE = {"office-decision-time", "track-application-complaint"}
# register entries that show what the document says, not only its status: a summary written from its own full text
SUMMARY = {"laws-022"}
# reform items on the same subject as an entry of the register
RELATED = {"governance-agenda-018": "laws-022", "governance-agenda-019": "laws-022", "governance-agenda-021": "laws-022", "governance-agenda-027": "laws-022"}
# published reports: what each card says. Report 001: its file did not load, so nothing is said of its contents. Report 002: figures read on printed pages 28 and 29.
REPORT = {
    "report-001": {"en": "A committee's proposals to the government, not decisions. The 13 member committee was set up by a Prime Minister level decision of 14 Poush 2082 and handed in its report on 3 Chaitra 2082. The full report has 1,049 pages.",
                   "ne": "यी सरकारलाई समितिले दिएका सुझाव हुन्, निर्णय होइनन्। २०८२ पुस १४ को प्रधानमन्त्रीस्तरीय निर्णयले बनेको १३ सदस्यीय समितिले २०८२ चैत ३ मा प्रतिवेदन बुझाएको हो। पूरा प्रतिवेदन १,०४९ पृष्ठको छ।", "year": "2082 (2026)", "src": "opmcm.gov.np"},
    "report-002": {"en": "By mid-July 2025, 65.1 percent of the 1,900 milestones in the plans of 28 bodies were completed, up from 48.5 percent a year before and 41.8 percent the year before that. Of 996 activities, 448 were completed.",
                   "ne": "२०८२ असारसम्म २८ निकायका कार्ययोजनाका १,९०० माइलस्टोनमध्ये ६५.१ प्रतिशत सम्पन्न भए। त्यसअघिका दुई वर्षमा यो ४८.५ र ४१.८ प्रतिशत थियो।", "year": "2081/82 (2024/25)", "src": "giwmscdnone.gov.np"}}

# Answers read again at their sources on 28 Dec 2026: the two Nepal Rastra Bank circulars page by page, the ten bank pages,
# the ADB project page, the ADB news release and the World Bank press release.
DPI_A = {
    "en": "A joint World Bank and ADB project. The World Bank approved USD 50 million on 9 February 2026 and ADB approved a USD 40 million concessional loan on 10 March 2026; ADB's project page puts the total cost at about USD 90 million. The lenders say it funds an integrated citizen service portal, a secure government wide data exchange, a digital store for verifiable credentials, an integrated social registry, cyber security and data governance, and the digitalisation of about 11 high impact services, among them land administration.",
    "ne": "विश्व बैंक र एसियाली विकास बैंक (एडीबी) को संयुक्त परियोजना। विश्व बैंकले सन् २०२६ फेब्रुअरी ९ मा ५ करोड अमेरिकी डलर र एडीबीले सन् २०२६ मार्च १० मा ४ करोड अमेरिकी डलरको सहुलियतपूर्ण ऋण स्वीकृत गरेका हुन्; एडीबीको परियोजना पृष्ठले कुल लागत करिब ९ करोड अमेरिकी डलर देखाएको छ। ऋणदाताका अनुसार यसले एकीकृत नागरिक सेवा पोर्टल, सरकारभरिको सुरक्षित डाटा एक्सचेन्ज, प्रमाणित कागजात राख्ने डिजिटल भण्डार, एकीकृत सामाजिक रजिस्ट्री, साइबर सुरक्षा र डाटा सुशासन, र भूमि प्रशासनसहित करिब ११ वटा बढी प्रभाव पार्ने सेवाको डिजिटलीकरणमा लगानी गर्छ।",
}
FAQ_KEEP = ["office-decision-time", "track-application-complaint", "dollar-card-how", "dollar-card-banks", "it-companies-foreign-payments", "freelancers-service-exporters",
            "telecom-and-it-other-changes", "dpi-90-million"]
HOME = {"office-decision-time", "track-application-complaint", "dollar-card-how", "dollar-card-banks", "it-companies-foreign-payments", "freelancers-service-exporters", "dpi-90-million"}


def ne_num(n):
    return str(n).translate(str.maketrans("0123456789", "०१२३४५६७८९"))


def clean(v):
    """An en dash in a title or a note becomes a plain hyphen; addresses are left as they are."""
    return v.replace("\u2013", "-").replace("\u2014", ", ") if isinstance(v, str) else v


def main():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    ent_path = DATA / "entries.json"
    ent = json.loads(ent_path.read_text(encoding="utf-8"))

    # 1. the register
    on_site = {}
    reg = []
    for x in d["entries"]:
        if x.get("already_on_site_as"):
            on_site.setdefault(x["already_on_site_as"], x)
            continue
        if x["relevance"] != "core" or x.get("same_as") or x["id"] in SKIP:
            continue
        assert x["src_url"].startswith("https://") and x["status"] in STAGE, x["id"]
        x = {k: (v if k in ("url", "src_url") else clean(v)) for k, v in x.items()}
        x["name"] = NAME_FIX.get(x["id"], x["name"])
        reg.append({"id": x["id"], "group": x["group"], "name": x["name"], "name_ne": x["name_ne"],
                    "translated": bool(x.get("name_is_translation")), "tag": x["tag"], "stage": STAGE[x["status"]],
                    "detail": x["status_detail"], "by": x.get("by", ""), "by_ne": x.get("by_ne", ""), "year": x.get("year", ""),
                    "url": x.get("url") or x["src_url"], "src": x["src"], "src_url": x["src_url"], "read_on": x["read_on"],
                    "listed_only": x["confirmed_by"].startswith("named on an official list"), "keywords": x.get("keywords", ""),
                    **({"summary": x["summary"], "summary_ne": x["summary_ne"]} if x["id"] in SUMMARY else {}),
                    **({"related": RELATED[x["id"]]} if x["id"] in RELATED else {})})
    for x in d["reports"]:
        r = REPORT[x["id"]]
        reg.append({"id": x["id"], "group": "reports", "name": x["name"], "name_ne": x["name_ne"], "translated": True, "tag": "Report", "stage": "published",
                    "detail": r["en"], "by": x["by"], "by_ne": x["by_ne"], "year": r["year"], "url": x["url"], "src": r["src"], "src_url": x["url"], "read_on": x["read_on"],
                    "listed_only": False, "keywords": "report progress governance sushasan pragati pratibedan प्रतिवेदन सुशासन प्रगति", "summary": r["en"], "summary_ne": r["ne"]})
    reg.sort(key=lambda r: GROUP_ORDER.index(r["group"]))
    (DATA / "policies.json").write_text(json.dumps({"read_on": READ_ON, "groups": GROUP_ORDER, "entries": reg}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 2. a stage on the policies the site already lists
    n_stage = 0
    for e in ent["entries"]:
        if e["c"] == "policies" and e["name"] in on_site:
            e["stage"] = STAGE[on_site[e["name"]]["status"]]
            n_stage += 1

    # 3. the investment, under Highlighted
    inv = {"c": "highlighted", "id": "investment-001", "name": "Nepal Digital Transformation Project", "name_ne": "", "tag": "Investment",
           "by": "World Bank and Asian Development Bank", "by_ne": "विश्व बैंक र एसियाली विकास बैंक",
           "summary": DPI_A["en"], "summary_ne": DPI_A["ne"],
           "facts": [{"k": "amount", "v": "About USD 90 million in total", "v_ne": "कुल करिब ९ करोड अमेरिकी डलर"},
                     {"k": "wb", "v": "USD 50 million, approved 9 February 2026", "v_ne": "५ करोड अमेरिकी डलर, सन् २०२६ फेब्रुअरी ९ मा स्वीकृत"},
                     {"k": "adb", "v": "USD 40 million concessional loan, approved 10 March 2026, signed 27 April 2026",
                      "v_ne": "४ करोड अमेरिकी डलर सहुलियतपूर्ण ऋण, सन् २०२६ मार्च १० मा स्वीकृत, अप्रिल २७ मा सम्झौता"}],
           "url": "https://www.adb.org/projects/59512-001/main", "src": "adb.org and worldbank.org", "src_ne": "adb.org र worldbank.org",
           "src_url": "https://www.adb.org/projects/59512-001/main", "read_on": READ_ON, "featured": True,
           "keywords": "DPI digital public infrastructure World Bank ADB loan 90 million investment डिजिटल सार्वजनिक पूर्वाधार लगानी ऋण"}
    ent["entries"] = [e for e in ent["entries"] if e.get("id") != "investment-001"]
    ent["entries"].append(inv)

    # 4. notes that name the counts
    n_pol = sum(1 for e in ent["entries"] if e["c"] == "policies") + len(reg)
    ent["notes"]["policies"] = {
        "en": f"{n_pol} documents and commitments, each named on an official page or document read on 28 or 29 Dec 2026. The status is what that page showed on that day. English names of documents published only in Nepali are our translations. Whether an announced commitment was carried out was not checked. Not in yet: the contents of the Good Governance Roadmap 2082, published on 15 Chaitra 2082; its file did not load.",
        "ne": f"{ne_num(n_pol)} दस्तावेज र प्रतिबद्धता, हरेक सन् २०२६ डिसेम्बर २८ वा २९ मा पढिएको आधिकारिक पृष्ठ वा दस्तावेजमा उल्लेख भएको। अवस्था त्यस दिन सो पृष्ठले देखाएअनुसार हो। नेपालीमा मात्र प्रकाशित दस्तावेजका अङ्ग्रेजी नाम हाम्रा अनुवाद हुन्। घोषित प्रतिबद्धता कार्यान्वयन भए नभएको जाँचिएको छैन। अझै नराखिएको: २०८२ चैत १५ मा प्रकाशित सुशासन मार्गचित्र २०८२ को विवरण, किनभने त्यसको फाइल खुलेन।"}
    ent["notes"]["highlighted"] = {
        "en": "3 confirmed entries. A project appears here only when an official page or document names it. News reports about a data centre project at the Nepal Infrastructure Summit give differing figures, so that one waits for an official page.",
        "ne": "३ वटा पुष्टि भएका प्रविष्टि। आधिकारिक पृष्ठ वा दस्तावेजमा नाम आएपछि मात्र परियोजना यहाँ राखिन्छ। नेपाल पूर्वाधार सम्मेलनको डाटा सेन्टर परियोजनाबारे समाचारमा फरक फरक अङ्क छन्, त्यसैले त्यसका लागि आधिकारिक पृष्ठ कुरिएको छ।"}
    ent_path.write_text(json.dumps(ent, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # 5. common questions
    by_id = {f["id"]: f for f in d["faq"]}
    faq = []
    for fid in FAQ_KEEP:
        f = by_id[fid]
        assert f["status"].startswith("confirmed"), fid
        a = DPI_A if fid == "dpi-90-million" else dict(f["a"])
        srcs = [{"label": s["label"].replace("clause 7 (pages 178 to 180)", "clause 7 (printed pages 178 to 180)"), "url": s["url"]} for s in f["sources"]]
        faq.append({"id": fid, "group": "office" if fid in FAQ_OFFICE else "money", "home": fid in HOME, "status": "confirmed", "q": f["q"], "a": a, "sources": srcs, "read_on": "2026-12-29" if fid in READ_29 else READ_ON})
    (DATA / "faq.json").write_text(json.dumps(faq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    txt = json.dumps([[{k: v for k, v in r.items() if k not in ("url", "src_url")} for r in reg], [(f["q"], f["a"]) for f in faq], inv], ensure_ascii=False)
    assert "\u2014" not in txt and "\u2013" not in txt, "dash in the text"
    from collections import Counter
    print("register", len(reg), dict(Counter(r["group"] for r in reg)))
    print("stages", dict(Counter(r["stage"] for r in reg)), "| staged on site:", n_stage, "| policies in all:", n_pol, "| faq:", len(faq))


if __name__ == "__main__":
    main()
