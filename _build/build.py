#!/usr/bin/env python3
"""מחולל האתר radiationtest.co.il. כל עמוד נבנה מתבנית אחת (כותרת, ניווט, כותרת תחתונה, Schema)."""
import re
import json, os, html, datetime, importlib.util, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://radiationtest.co.il"
TODAY = "2026-12-30"
PHONE = "03-6022210"
TEL = "+97236022210"
SITE_NAME = "קווי מתח: מגבלות ופתרונות"

S = {  # מקורות רשמיים
 "moep_elf": "https://www.gov.il/he/pages/radiation_of_electrical_frequency",
 "expo": "https://www.gov.il/BlobFolder/guide/radiation_of_electrical_frequency/he/radiation_non_ionizing_magneticradiationexposure.pdf",
 "committee": "https://www.gov.il/BlobFolder/guide/radiation_of_electrical_frequency/he/radiation_non_ionizing_vadat_mumchim.pdf",
 "iecguide": "https://www.gov.il/BlobFolder/guide/radiation_of_electrical_frequency/he/radiation_non_ionizing_infrastructure-planning-iec.pdf",
 "meas": "https://www.gov.il/BlobFolder/policy/non_ionizing_radiation_procedures_and_guidelines/ar/radiation_non_ionizing_ELF_frequenct_measuring_instructions.pdf",
 "exprep": "https://www.gov.il/BlobFolder/service/type-permit/he/exposure-level.docx",
 "measrep": "https://www.gov.il/BlobFolder/service/activation-permit-to-power-facility/he/radiation_non_ionizing_measurement_report.docx",
 "permit": "https://www.gov.il/he/service/activation-permit-to-power-facility",
 "law": "https://www.gov.il/he/pages/non_ionizing_radiation_law",
 "policy": "https://www.gov.il/he/pages/policy_non_ionizing_radiation",
 "eia": "https://www.gov.il/BlobFolder/policy/according-to-government-decisions/he/planning_electricity.docx",
 "tama41": "https://www.gov.il/he/pages/tama_41",
 "ea_und": "https://www.gov.il/he/pages/ekronot_hatmana_29032023",
 "ea_und_pdf": "https://www.gov.il/BlobFolder/reports/ekronot_hatmana_29032023/he/Files_General_hatmanat_kavim_final_29032023.pdf",
 "ea_65702": "https://www.gov.il/BlobFolder/policy/65702/he/Files_Hachlatot_65702nn.pdf",
 "kn2020": "https://fs.knesset.gov.il/globaldocs/MMM/423a4c93-5518-eb11-811a-00155d0af32a/2_423a4c93-5518-eb11-811a-00155d0af32a_11_17706.pdf",
 "kn2005": "https://fs.knesset.gov.il/globaldocs/MMM/4def26e4-9732-e811-80de-00155d0a0235/2_4def26e4-9732-e811-80de-00155d0a0235_11_7791.pdf",
 "kn2004": "https://fs.knesset.gov.il/globaldocs/MMM/42b890da-8d32-e811-80de-00155d0a0235/2_42b890da-8d32-e811-80de-00155d0a0235_11_7624.pdf",
 "knsup": "https://fs.knesset.gov.il/24/SecondaryLaw/24_scl_rp_692968.pdf",
 "mev_rail": "https://library.mevaker.gov.il/sites/DigitalLibrary/Pages/Reports/162-38.aspx",
 "mev_edu": "https://library.mevaker.gov.il/sites/DigitalLibrary/Pages/Reports/407-6.aspx",
 "mev_golan": "https://library.mevaker.gov.il/sites/DigitalLibrary/Pages/Reports/8792-13.aspx",
 "mev58": "https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/1950-2008/2007-58a/2008-58a-301-Seviva.docx",
 "mev59": "https://library.mevaker.gov.il/sites/DigitalLibrary/Documents/2009-59b-219-Krina.doc",
 "tlv_plan": "https://gisn.tel-aviv.gov.il/taba_raster/5062_HDSV.pdf",
 "tama65": "https://www.gov.il/BlobFolder/dynamiccollectorresultitem/tma65_2/he/planning_eis_tas_tma_65.2_tas.pdf",
 "tlv_mish": "https://www.tel-aviv.gov.il/Residents/Environment/Sharedocs/35069414.pdf",
 "tlv_rad": "https://www.tel-aviv.gov.il/Residents/Environment/Pages/Radiation.aspx",
 "holon": "https://www.holon.muni.il/Residents/Environment/FreeInfoEnvironmentQuality/Pages/Radiation.aspx",
 "rosh": "https://www.rosh-haayin.muni.il/designFiles/5001659343618rand.pdf",
}

def L(key, text):
    return f'<a href="{S[key]}" rel="noopener" target="_blank">{text}<span class="sr"> (נפתח בחלון חדש)</span></a>'

NAV = [
 ("restrictions.html", "מגבלות ומרחקים"),
 ("surveys.html", "סקרים ודוחות"),
 ("how-survey.html", "איך מבצעים סקר"),
 ("solutions.html", "פתרונות"),
 ("calculators.html", "מחשבונים"),
 ("faq.html", "שאלות ותשובות"),
 ("contact.html", "צור קשר"),
]
FOOT_GROUPS = [
 ("מגבלות ומדידה", [("restrictions.html","מגבלות ומרחקים"),("surveys.html","סקרים ודוחות שפורסמו"),("how-survey.html","איך מבצעים סקר"),("measurement-vs-calculation.html","מדידה מול חישוב"),("sample-report.html","מבנה דוח לדוגמה")]),
 ("פתרונות", [("solutions.html","כל הפתרונות"),("phase-arrangement.html","סידור פאזות"),("undergrounding-relocation.html","הטמנה והעתקת קו"),("occupancy-zones.html","תכנון אזורי שהייה"),("authorities.html","עבודה מול הרשויות")]),
 ("כלים ומידע", [("calc-field.html","מחשבון שדה לפי מרחק"),("calc-phases.html","השוואת סידורי פאזות"),("faq.html","שאלות ותשובות"),("glossary.html","מילון מונחים"),("contact.html","בקשת הצעת מחיר")]),
]

LOGO = ('<svg viewBox="0 0 40 40" aria-hidden="true" focusable="false"><rect width="40" height="40" rx="10" fill="#0F2A3D"/>'
        '<path d="M20 6 13 34M20 6l7 28M15.2 25h9.6M16.6 18.5h6.8M11 12h18M12 12v3M28 12v3M20 6v3" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
        '<path d="M4 30c5-3 10-3 16 0s11 3 16 0" stroke="#E59A5C" stroke-width="1.8" fill="none" stroke-linecap="round"/></svg>')

CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; "
       "connect-src 'self' https://formsubmit.co; form-action 'self' https://formsubmit.co; base-uri 'self'; object-src 'none'")

ORG = {
 "@context": "https://schema.org", "@type": "ProfessionalService", "@id": BASE + "/#service",
 "name": "רזאור: קווי מתח, מגבלות ופתרונות", "url": BASE + "/",
 "description": "סקרי שדה מגנטי מקווי מתח עליון, מתח על ומתח גבוה, חישובי תלת־ממד והתאמת אזורי שהייה לתוכנית, בהובלת ד״ר לירן רז.",
 "telephone": "+972-3-6022210", "email": "info@razore.co.il", "areaServed": "IL",
 "address": {"@type": "PostalAddress", "streetAddress": "ז׳בוטינסקי 61, ב.ס.ר סיטי C, קומה 23", "addressLocality": "פתח תקווה", "addressCountry": "IL"},
 "founder": {"@type": "Person", "name": "ד״ר לירן רז", "sameAs": ["https://orcid.org/0000-0003-3894-1781"]},
 "parentOrganization": {"@type": "Organization", "name": "רזאור הנדסה וייעוץ בע״מ"},
 "knowsAbout": ["שדה מגנטי בתדר רשת החשמל", "קווי מתח עליון", "סידור פאזות", "הטמנת קווי חשמל", "חוק הקרינה הבלתי מייננת"],
}

def head(p):
    url = BASE + "/" + ("" if p["slug"] == "index.html" else p["slug"])
    ld = [ORG]
    if p["slug"] != "index.html":
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "ראשי", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["crumb"], "item": url}]})
    else:
        ld.append({"@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME, "url": BASE + "/", "inLanguage": "he-IL", "publisher": {"@id": BASE + "/#service"}})
    if p.get("article"):
        ld.append({"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "inLanguage": "he-IL",
                   "author": {"@type": "Person", "name": "ד״ר לירן רז"}, "publisher": {"@id": BASE + "/#service"},
                   "datePublished": TODAY, "dateModified": TODAY, "mainEntityOfPage": url})
    if p.get("faq"):
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in p["faq"]]})
    if p.get("app"):
        ld.append({"@context": "https://schema.org", "@type": "WebApplication", "name": p["h1"], "applicationCategory": "EngineeringApplication", "operatingSystem": "Any", "inLanguage": "he-IL", "url": url, "isAccessibleForFree": True})
    robots = '<meta name="robots" content="noindex,follow">' if p.get("noindex") else ''
    lds = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    return f'''<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["desc"])}">
{robots}<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="he_IL"><meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["desc"])}"><meta property="og:url" content="{url}">
<meta name="theme-color" content="#0F2A3D">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/heebo-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
{lds}</head>'''

def strip(s):
    import re
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()

def header(slug):
    items = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if h == slug else ""}>{t}</a></li>' for h, t in NAV)
    return f'''<body>
<a class="skip" href="#main">דלג לתוכן הראשי</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="./">{LOGO}<span>קווי מתח ומגבלות<small>רזאור · ד״ר לירן רז</small></span></a>
<button class="menu-toggle" aria-expanded="false" aria-controls="mainnav">תפריט</button>
<nav id="mainnav" class="mainnav" aria-label="ניווט ראשי"><ul>{items}</ul></nav>
<a class="btn btn-primary header-cta" href="tel:{TEL}">{PHONE}</a>
</div></header>'''

def page_head(p):
    if p["slug"] == "index.html":
        return ""
    return f'''<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="פירורי לחם"><ol><li><a href="./">ראשי</a></li><li aria-current="page">{p["crumb"]}</li></ol></nav>
<h1>{p["h1"]}</h1>{f'<p class="lead">{p["lead"]}</p>' if p.get("lead") else ''}
</div></section>'''

CTA = f'''<section class="cta-band"><div class="wrap">
<h2>יש לכם מגרש, תוכנית או מבנה ליד קו מתח?</h2>
<p>שלחו לנו תשריט או כתובת ונחזור עם הערכה ראשונית של מה כדאי לבדוק, בהיקף שמתאים לשלב התכנון.</p>
<div class="actions"><a class="btn btn-primary" href="contact.html">לבקשת הצעת מחיר</a><a class="btn btn-ghost" href="tel:{TEL}">{PHONE}</a></div>
</div></section>'''

def footer():
    cols = "".join(f'<div><h2>{t}</h2><ul>' + "".join(f'<li><a href="{h}">{n}</a></li>' for h, n in links) + '</ul></div>' for t, links in FOOT_GROUPS)
    return f'''<footer class="site-footer"><div class="wrap"><div class="cols">
<div><img class="foot-logo" src="assets/brand/razore-logo-light.svg" alt="רזאור" width="150" height="45" loading="lazy">
<p>סקרי שדה מגנטי מקווי חשמל, חישובים בתלת־ממד וליווי מול הרשויות, בהובלת ד״ר לירן רז.</p>
<p>טלפון משרד: <a href="tel:{TEL}">{PHONE}</a><br>דוא״ל: <a href="mailto:info@razore.co.il">info@razore.co.il</a></p>
<p>באתרי הקבוצה: <a href="https://krina.co.il/">בדיקות קרינה בבית ובפרויקט</a></p></div>
{cols}</div>
<div class="legal">רזאור הנדסה וייעוץ בע״מ · ז׳בוטינסקי 61, ב.ס.ר סיטי C, קומה 23, פתח תקווה ·
<a href="accessibility.html">הצהרת נגישות</a> · <a href="privacy.html">מדיניות פרטיות</a> · <a href="terms.html">תנאי שימוש</a> · <a href="glossary.html">מילון מונחים</a><br>
המידע באתר הוא מידע מקצועי כללי ואינו מחליף סקר, חוות דעת או הנחיה של רשות מוסמכת.</div>
</div></footer>
<div class="cookie" id="cookie" role="region" aria-label="הודעת עוגיות"><p>האתר אינו משתמש בעוגיות מעקב או בכלי אנליטיקה. הדפדפן שומר רק את סגירת ההודעה ואת העדפות הנגישות. פרטים ב<a href="privacy.html">מדיניות הפרטיות</a>.</p><button class="btn btn-dark" id="cookie-ok" type="button">הבנתי</button></div>
<script src="assets/site.js" defer></script>
<script src="a11y-widget.js" defer data-statement="accessibility.html"></script>'''

def render(p):
    body = p["body"]
    extra = '<script src="assets/calc.js" defer></script>' if p.get("calc") else ''
    cta = "" if p.get("nocta") else CTA
    body = re.sub(r'<div class="table-wrap"><table([^>]*)><caption>(.*?)</caption>', lambda m: '<div class="table-wrap" tabindex="0" role="region" aria-label="'+re.sub("<[^>]+>","",m.group(2)).replace('"',"")+'"><table'+m.group(1)+'><caption>'+m.group(2)+'</caption>', body)
    return head(p) + "\n" + header(p["slug"]) + f'\n<main id="main">{page_head(p)}{body}{cta}</main>\n' + footer() + extra + "\n</body></html>\n"

def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "_build", name + ".py"))
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m

if __name__ == "__main__":
    pages = []
    for mod in ["pages_a", "pages_b", "pages_c"]:
        pages += load(mod).PAGES
    for p in pages:
        out = render(p)
        if p["slug"] == "404.html": out = out.replace('<meta charset="utf-8">', '<meta charset="utf-8"><base href="/">', 1)
        open(os.path.join(ROOT, p["slug"]), "w", encoding="utf-8").write(out)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p in pages:
        if p.get("noindex"):
            continue
        u = BASE + "/" + ("" if p["slug"] == "index.html" else p["slug"])
        sm.append(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>')
    sm.append('</urlset>')
    open(os.path.join(ROOT, "sitemap.xml"), "w").write("\n".join(sm) + "\n")
    print(len(pages), "pages")
