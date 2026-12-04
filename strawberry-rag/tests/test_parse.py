from kb.crawl import canonical_url, doc_id_for, section_links
from kb.parse import categorize, normalize_date, parse_page

SEED = """
<html><body><main>
<h2>Pests and Disorders</h2>
<h3>Invertebrates</h3>
<div><a href="/home-and-landscape/aphids/">Aphids</a> <a href="/home-and-landscape/thrips">Thrips</a></div>
<h3>Plant Diseases</h3>
<div><a href="/home-and-landscape/gray-mold/">Gray Mold</a></div>
</main></body></html>
"""

PMG = """
<html><body><h1>Lygus Bug</h1><main><div class="col-md-12 col-lg-10">
<h2>Description of the Pest</h2><div><p>Adults are about 0.25 inch long.</p></div>
<h2>Management</h2>
<h3>Monitoring and Treatment Decisions</h3>
<div><p>Use a beat sheet.</p>
<table class="table-treatment-legacy">
 <thead><tr><th></th><th>Common name</th><th>Amount per acre</th><th>REI&Dagger;</th><th>PHI&Dagger;</th></tr>
 <tr><th></th><th>(Example trade name)</th><th></th><th>(hours)</th><th>(days)</th></tr></thead>
 <tr><td colspan="5">Not all registered pesticides are listed. The following are ranked with the pesticides having the greatest IPM value listed first and the most effective and least harmful at the top.</td></tr>
 <tr><th>A.</th><th colspan="4">NALED</th></tr>
 <tr><td></td><td>(Dibrom 8E)</td><td>1 pt</td><td>48</td><td>1</td></tr>
 <tr><td></td><td colspan="4">MODE-OF-ACTION GROUP NUMBER<sup>1</sup>: 1B</td></tr>
 <tr><td></td><td colspan="4">. . . PLUS . . .</td></tr>
 <tr><td></td><th colspan="4">THIAMETHOXAM</th></tr>
 <tr><td></td><td>(Actara)</td><td>4 oz</td><td>12</td><td>3</td></tr>
 <tr><td></td><td colspan="4">MODE-OF-ACTION GROUP NUMBER<sup>1</sup>: 4A</td></tr>
 <tr><td></td><td colspan="4">COMMENTS: Do not apply above 90&deg;F.</td></tr>
 <tr><td colspan="5">ORGANIC OPTIONS</td></tr>
 <tr><th>B.</th><th colspan="4">AZADIRACHTIN#</th></tr>
 <tr><td></td><td>(Neemix 4.5)</td><td>Label rates</td><td>4</td><td>0</td></tr>
</table></div>
<table class="table-key"><tr><td>&Dagger; Restricted entry interval (REI) is the number of hours.</td></tr></table>
</div>
<aside><p><strong>UC IPM Pest Management Guidelines: Strawberry<br/>UC ANR Publication 3468</strong></p>
<p>F.G. Zalom (emeritus), Entomology, UC Davis</p></aside>
<div class="update-date"><p>Text Updated: 07/18<br/>Treatment Table Updated: 07/18</p></div>
</main></body></html>
"""

PEST_NOTES = """
<html><body><main><header><h1>Strawberry Crown Moth</h1>
<div class="info"><ul><li><em>Synanthedon bibionipennis</em></li></ul></div></header>
<div class="content-body">
<span class="in-nav-mobile"><ul><li><a href="#ID">Identification</a></li></ul></span>
<h2 id="ID">Identification</h2><p>Larvae are white with a brown head.</p>
<img src="x.jpg"><figcaption>Adult moth. Credit: someone</figcaption>
<h2>Solutions</h2><p>Remove damaged plants.</p>
<div class="alert alert-warning">The pesticide information on this page may become out of date.</div>
<h2>References</h2><p>Flint, M. L. 2018. Pests of the Garden and Small Farm.</p>
<h2>Publication Information</h2><div class="authors"><p><strong>Pest Notes</strong>: X</p></div>
</div></main></body></html>
"""


def test_canonical_url_and_doc_id():
    assert canonical_url("HTTPS://IPM.ucanr.edu/agriculture/strawberry/aphids#x") == \
        "https://ipm.ucanr.edu/agriculture/strawberry/aphids/"
    assert canonical_url("https://ipm.ucanr.edu/PMG/x.html?y=1") == "https://ipm.ucanr.edu/PMG/x.html"
    assert doc_id_for("pmg", "https://ipm.ucanr.edu/agriculture/strawberry/Lygus-Bug/") == "pmg__lygus-bug"


def test_section_links_only_inside_named_section():
    links = section_links(SEED, "https://ipm.ucanr.edu/home-and-landscape/strawberry/", ["Invertebrates"])
    assert [u for u, _ in links] == ["https://ipm.ucanr.edu/home-and-landscape/aphids/",
                                     "https://ipm.ucanr.edu/home-and-landscape/thrips/"]


def test_normalize_date():
    assert normalize_date("Updated: 07/2013") == "2013-07"
    assert normalize_date("07/18") == "2018-07"
    assert normalize_date(None) is None


def test_categorize_prefers_deepest_heading():
    assert categorize(["Management", "Biological Control"]) == "biological_control"
    assert categorize(["Description of the Pest", "Twospotted spider mite"]) == "identification"
    assert categorize(["Management", "Monitoring and Treatment Decisions"]) == "monitoring"
    assert categorize(["Something else"]) == "overview"


def test_pmg_page_treatments_metadata_and_categories():
    doc = parse_page(PMG, "https://ipm.ucanr.edu/agriculture/strawberry/lygus-bug/")
    assert doc["template"] == "pmg" and doc["title"] == "Lygus Bug"
    assert doc["dates"]["text_updated"] == "2018-07"
    assert "Publication 3468" in doc["publication"]
    assert doc["authors"] == ["F.G. Zalom (emeritus), Entomology, UC Davis"]

    a, b = doc["treatments"]
    assert a["active_ingredient"] == "NALED PLUS THIAMETHOXAM"
    assert a["mode_of_action"] == "1B / 4A"
    assert [p["trade_name"] for p in a["products"]] == ["Dibrom 8E", "Actara"]
    assert a["products"][0]["REI‡ (hours)"] == "48"
    assert a["comments"].startswith("Do not apply above 90")
    assert b["group"] == "ORGANIC OPTIONS"

    cats = {(" > ".join(s["heading_path"]), s["category"]) for s in doc["sections"]}
    assert ("Description of the Pest", "identification") in cats
    assert ("Management > Monitoring and Treatment Decisions", "monitoring") in cats
    assert ("Management > Monitoring and Treatment Decisions", "chemical_control") in cats
    chem = [b for s in doc["sections"] if s["category"] == "chemical_control" for b in s["blocks"]]
    assert [b["type"] for b in chem] == ["table_note", "treatment", "treatment", "table_note"]


def test_pest_notes_page_drops_chrome_and_keeps_references_separate():
    doc = parse_page(PEST_NOTES, "https://ipm.ucanr.edu/home-and-landscape/strawberry-crown-moth/")
    assert doc["template"] == "pest_notes"
    assert doc["scientific_name"] == "Synanthedon bibionipennis"
    text = " ".join(b["text"] for s in doc["sections"] for b in s["blocks"])
    assert "Larvae are white" in text and "Remove damaged plants" in text
    assert "Credit" not in text            # photo captions dropped
    assert "Flint" not in text             # references kept out of the content
    assert "Pest Notes" not in text        # publication box is metadata
    assert "out of date" not in text       # disclaimer goes to notices
    assert doc["references"] == ["Flint, M. L. 2018. Pests of the Garden and Small Farm."]
    assert doc["notices"]
    assert [s["category"] for s in doc["sections"]] == ["identification", "management"]
