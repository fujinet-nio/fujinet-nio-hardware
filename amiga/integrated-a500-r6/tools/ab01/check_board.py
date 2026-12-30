"""Check the live schematic against the reviewed subset, without saving CAD."""
import json
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCH = HERE.parents[1] / "development/integrated-a500-r6.kicad_sch"


def extract(xml):
    tree = ET.parse(xml)
    refs = set("U100 U43 U61 U64 U66 U71 U72 U73 U82 U84 U85 U86 U93 U94 U98".split())
    result = {c.get("ref"): c.findtext("value") for c in tree.findall("components/comp")
              if c.get("ref") in refs | {"U20"}}
    for net in tree.findall("nets/net"):
        name = net.get("name")
        if name.startswith("unconnected-"):
            continue
        for node in net:
            ref, pin = node.get("ref"), node.get("pin")
            pad = ref + "." + pin
            match = re.match(r"GPIO(\d+)", node.get("pinfunction", ""))
            if ref == "U20" and match:
                result[pad + "/GPIO" + match[1]] = name
            elif ref in refs or pad in {"J40.53", "J40.18", "J40.19"} or name in {
                    "/HOST_RESET_N", "/AMIGA_RESET_N", "/AMIGA_RESET_N_C", "/Z_CFGIN_N"}:
                result[pad] = name
    return result


def check(actual):
    expected = json.loads((HERE / "pins.json").read_text())
    diff = [f"{k}: expected {expected.get(k)}, found {actual.get(k)}"
            for k in sorted(expected.keys() | actual.keys()) if expected.get(k) != actual.get(k)]
    if diff:
        raise ValueError("Review model assumptions before proceeding\n" + "\n".join(diff))


def verified_pins():
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / "actual.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format",
                        "kicadxml", "-o", str(xml), str(SCH)], check=True)
        pins = extract(xml)
        check(pins)
        return pins

def reset_wired(pins):
    if pins["U43.15"] != pins["U20.54/GPIO43"] or pins["U43.6"] != "/AMIGA_RESET_N_C":
        raise ValueError("Unsupported reset path. Review GPIO43 and U43 first.")
    source = pins["U43.5"]
    if source not in ("/GND", "/AMIGA_RESET_N_C"):
        raise ValueError("Unsupported U43.5 source " + source)
    return source == "/AMIGA_RESET_N_C"


if __name__ == "__main__":
    print(f"Matched {len(verified_pins())} reviewed part and pin entries")
