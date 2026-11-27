"""Build the FPO documentation site into docs/.

Run from the repository root:  python scripts/build.py
Reads fpo.ttl (the source of truth) and writes:
  docs/index.html                 documentation page (pyLODE + hand-written introduction)
  docs/fpo.{ttl,rdf,jsonld,nt}    current version in four serializations
  docs/<version>/fpo.*            the same files under the version number
  docs/<old version>/fpo.*        archived versions from versions/fpo-<version>.ttl
  docs/examples/*.ttl             examples
"""
import re
import shutil
import warnings
from pathlib import Path

import markdown
from pylode import OntPub
from rdflib import Graph, URIRef, OWL

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ONT = URIRef("https://w3id.org/fpo")
FORMATS = {"ttl": "turtle", "rdf": "xml", "jsonld": "json-ld", "nt": "nt"}


def serialize(g: Graph, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for ext, fmt in FORMATS.items():
        g.serialize(folder / f"fpo.{ext}", format=fmt, encoding="utf-8")


def main() -> None:
    g = Graph().parse(ROOT / "fpo.ttl")
    version = str(g.value(ONT, OWL.versionInfo))

    DOCS.mkdir(exist_ok=True)
    serialize(g, DOCS)
    serialize(g, DOCS / version)
    for old in sorted((ROOT / "versions").glob("fpo-*.ttl")):
        serialize(Graph().parse(old), DOCS / old.stem.removeprefix("fpo-"))
    shutil.copytree(ROOT / "examples", DOCS / "examples", dirs_exist_ok=True)

    html = OntPub(str(ROOT / "fpo.ttl")).make_html()

    intro = (ROOT / "scripts" / "intro.html").read_text(encoding="utf-8")
    intro = intro.replace("__VERSION__", version)
    changelog_md = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    changelog_md = re.sub(r"^# Changelog\s*", "", changelog_md)
    changelog_md = changelog_md.replace("](versions/fpo-0.1.0.ttl)", "](0.1.0/fpo.ttl)")
    changelog = ('<div class="section" id="changelog"><h2>Changelog</h2>'
                 + markdown.markdown(changelog_md) + "</div>")

    anchor = '<div class="section" id="classes">'
    assert anchor in html, "pyLODE output changed; update the anchor"
    html = html.replace(anchor, intro + "\n" + anchor, 1)
    html = html.replace('<div id="namespaces"', changelog + '\n<div id="namespaces"', 1) \
        if '<div id="namespaces"' in html else html.replace(
            "</div>\n    <div id=\"toc\">", changelog + "</div>\n    <div id=\"toc\">", 1)

    toc_anchor = '<a href="#classes">Classes</a>'
    toc_intro = ('<a href="#introduction">Introduction</a></h4></li><li><h4>')
    html = html.replace(toc_anchor, toc_intro + toc_anchor, 1)
    ns_anchor = '<a href="#namespaces">'
    if ns_anchor in html:
        html = html.replace(ns_anchor, '<a href="#changelog">Changelog</a></h4></li><li><h4>' + ns_anchor, 1)

    style = ("<style>#introduction pre{background:#f6f8fa;padding:10px 14px;border-radius:6px;"
             "overflow-x:auto}#changelog h2+h2,#changelog h3{margin-top:1.2em}</style></head>")
    html = html.replace("</head>", style, 1)

    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print(f"Built FPO {version} into {DOCS}")


if __name__ == "__main__":
    main()
