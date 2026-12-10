"""Finish a deck written by pptxgenjs: apply the course theme and add click builds.

    .venv/bin/python tools/slides/postprocess.py slides/L22_....pptx theme.json

1. Theme. pptxgenjs cannot write theme colours, so scheme colours would fall back to
   Office's palette. We write the course palette and fonts into ppt/theme/theme*.xml.
2. Builds. Every object whose name starts with "b<n> " appears on click n, with a short
   fade. Objects that share a number appear together. Objects without the prefix are
   on the slide from the start. Builds play in number order, so a slide reads as
   concept -> step -> step, the way it is taught.
"""
import json
import re
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

from lxml import etree

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
}
P = "{%s}" % NS["p"]
A = "{%s}" % NS["a"]
BUILD = re.compile(r"^b(\d+)\s")
FADE_MS = 300


# ----------------------------------------------------------------------------- theme
def apply_theme(xml: bytes, theme: dict) -> bytes:
    root = etree.fromstring(xml)
    scheme = root.find(".//a:clrScheme", NS)
    scheme.set("name", theme["name"])
    for key, hexval in theme["colors"].items():
        el = scheme.find(f"a:{key}", NS)
        if el is None:
            continue
        for child in list(el):
            el.remove(child)
        etree.SubElement(el, A + "srgbClr", val=hexval.upper())
    fonts = root.find(".//a:fontScheme", NS)
    fonts.set("name", theme["name"])
    fonts.find("a:majorFont/a:latin", NS).set("typeface", theme["headFontFace"])
    fonts.find("a:minorFont/a:latin", NS).set("typeface", theme["bodyFontFace"])
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


# ----------------------------------------------------------------------------- builds
def _el(tag, parent=None, **attrs):
    ns, name = tag.split(":")
    e = etree.Element("{%s}%s" % (NS[ns], name), **{k: str(v) for k, v in attrs.items()}) if parent is None \
        else etree.SubElement(parent, "{%s}%s" % (NS[ns], name), **{k: str(v) for k, v in attrs.items()})
    return e


def _cond(parent, delay):
    lst = _el("p:stCondLst", parent)
    _el("p:cond", lst, delay=delay)


def build_timing(groups: dict[int, list[tuple[str, str]]]):
    """groups: build number -> [(shape id, kind)] where kind is sp, pic or graphicFrame."""
    ids = iter(range(1, 10_000))
    timing = _el("p:timing")
    root_par = _el("p:par", _el("p:tnLst", timing))
    root = _el("p:cTn", root_par, id=next(ids), dur="indefinite", restart="never", nodeType="tmRoot")
    seq = _el("p:seq", _el("p:childTnLst", root), concurrent=1, nextAc="seek")
    main = _el("p:cTn", seq, id=next(ids), dur="indefinite", nodeType="mainSeq")
    clicks = _el("p:childTnLst", main)
    for n in sorted(groups):
        click = _el("p:cTn", _el("p:par", clicks), id=next(ids), fill="hold")
        _cond(click, "indefinite")
        inner = _el("p:cTn", _el("p:par", _el("p:childTnLst", click)), id=next(ids), fill="hold")
        _cond(inner, 0)
        effects = _el("p:childTnLst", inner)
        for i, (spid, _kind) in enumerate(groups[n]):
            eff = _el("p:cTn", _el("p:par", effects), id=next(ids), presetID=10, presetClass="entr", presetSubtype=0,
                      fill="hold", grpId=0, nodeType="clickEffect" if i == 0 else "withEffect")
            _cond(eff, 0)
            beh = _el("p:childTnLst", eff)
            # make visible ...
            cb = _el("p:cBhvr", _el("p:set", beh))
            t = _el("p:cTn", cb, id=next(ids), dur=1, fill="hold")
            _cond(t, 0)
            _el("p:spTgt", _el("p:tgtEl", cb), spid=spid)
            _el("p:attrName", _el("p:attrNameLst", cb)).text = "style.visibility"
            _el("p:strVal", _el("p:to", cb.getparent()), val="visible")
            # ... with a fade
            fx = _el("p:animEffect", beh, transition="in", filter="fade")
            cb2 = _el("p:cBhvr", fx)
            _el("p:cTn", cb2, id=next(ids), dur=FADE_MS)
            _el("p:spTgt", _el("p:tgtEl", cb2), spid=spid)
    prev = _el("p:prevCondLst", seq)
    _el("p:sldTgt", _el("p:tgtEl", _el("p:cond", prev, evt="onPrev", delay=0)))
    nxt = _el("p:nextCondLst", seq)
    _el("p:sldTgt", _el("p:tgtEl", _el("p:cond", nxt, evt="onNext", delay=0)))

    bld = _el("p:bldLst", timing)
    for n in sorted(groups):
        for spid, kind in groups[n]:
            if kind == "sp":
                _el("p:bldP", bld, spid=spid, grpId=0, animBg=1)
            elif kind == "graphicFrame":
                _el("p:bldAsOne", _el("p:bldGraphic", bld, spid=spid, grpId=0))
    if len(bld) == 0:
        timing.remove(bld)
    return timing


def add_builds(xml: bytes) -> tuple[bytes, int]:
    root = etree.fromstring(xml)
    tree = root.find("p:cSld/p:spTree", NS)
    groups = defaultdict(list)
    for shape in tree:
        kind = etree.QName(shape).localname
        nv = shape.find(".//p:cNvPr", NS)
        if nv is None:
            continue
        m = BUILD.match(nv.get("name", ""))
        if m:
            groups[int(m.group(1))].append((nv.get("id"), kind))
    old = root.find("p:timing", NS)
    if old is not None:
        root.remove(old)
    if not groups:
        return xml, 0
    timing = build_timing(groups)
    # <p:timing> goes after clrMapOvr / transition and before extLst.
    for tag in ("p:transition", "p:clrMapOvr", "p:cSld"):
        anchor = root.find(tag, NS)
        if anchor is not None:  # (lxml elements without children are falsy, so no `or` chain)
            break
    anchor.addnext(timing)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True), len(groups)


def main(deck: str, theme_json: str):
    theme = json.loads(Path(theme_json).read_text())
    src = Path(deck)
    tmp = src.with_suffix(".tmp.pptx")
    report = []
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename.endswith("/"):  # folder entries break cloud (OneDrive/SharePoint) opening
                continue
            data = zin.read(item.filename)
            if re.fullmatch(r"ppt/theme/theme\d+\.xml", item.filename):
                data = apply_theme(data, theme)
            elif m := re.fullmatch(r"ppt/slides/slide(\d+)\.xml", item.filename):
                data, clicks = add_builds(data)
                report.append((int(m.group(1)), clicks))
            zout.writestr(item, data)
    tmp.replace(src)
    print("builds per slide: " + ", ".join(f"{n}:{c}" for n, c in sorted(report)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
