"""Products, versions and epics files, shared by the cost and site scripts (naming rules: CORE-V1-E0-55).

Every product has one folder with a folder per version, docs/<product folder>/v<N>/, holding its
EPICS.md. Story IDs are <PRODUCT>-V<N>-E<epic>-<NN>; IDs written before a rename (MVP1-E3-02, or
the short-lived SVC-V1-E3-02, or an agent story moved to its own epic on 11 Dec 2026) are translated with docs/process/id-map.json, for frozen data
(roadmap v1 to v6).
"""
import json
import os
import re

ID_MAP = "docs/process/id-map.json"
# prefix -> (folder, name), the lowest layer first: the order of the cost tables.
PRODUCTS = {
    "CORE": ("docs/platform/core/shared", "Platform Core (shared)"),
    "GATEWAY": ("docs/platform/core/gateway", "Gateway"),
    "SERVICEKIT": ("docs/platform/core/service-kit", "Service kit"),
    "SVC": ("docs/services/shared", "Platform services (shared)"),
    "IDENTITY": ("docs/services/identity", "Identity"),
    "UPLOAD": ("docs/services/upload", "Upload"),
    "EXTRACTION": ("docs/services/extraction", "LLM Extraction"),
    "REVIEW": ("docs/services/review", "Human Review"),
    "PAYMENT": ("docs/services/payment", "Payment"),
    "DELIVERY": ("docs/services/delivery", "Delivery"),
    "DOCFLOW": ("docs/apps/docflow", "DocFlow"),
    "AUTOREP": ("docs/apps/autorep", "AutoRep"),
    "01SCALE": ("docs/01scale", "01scale"),
}
EPIC_ID = re.compile(r"^([0-9A-Z]+)-(V\d+)-E(\d+)")

_map = None


def new_id(old):
    """Today's ID for an ID written before a rename; an ID that is already current is returned as it is."""
    global _map
    if _map is None:
        _map = json.load(open(ID_MAP, encoding="utf-8"))
    return _map["stories"].get(old) or _map["epics"].get(old) or _map["second_rename"]["stories"].get(old) \
        or _map["second_rename"]["epics"].get(old) or _map["agent_epics"]["stories"].get(old) or old


def epics_file(product, version):
    """docs/<product folder>/v<N>/EPICS.md for ("IDENTITY", "V1")."""
    return f"{PRODUCTS[product][0]}/{version.lower()}/EPICS.md"


def epics_files(version="V1", include=None):
    """Every product's epics file for a version that exists, in layer order."""
    return [(p, epics_file(p, version)) for p in PRODUCTS
            if (include is None or p in include) and os.path.exists(epics_file(p, version))]


def epic_of(story_id):
    """IDENTITY-V1-E1-02 -> IDENTITY-V1-E1."""
    m = EPIC_ID.match(story_id)
    return f"{m.group(1)}-{m.group(2)}-E{m.group(3)}" if m else None


def epic_sort_key(epic):
    m = EPIC_ID.match(epic)
    order = list(PRODUCTS)
    return (order.index(m.group(1)) if m.group(1) in order else 99, m.group(2), int(m.group(3)))


def epic_names(version="V1"):
    """{"CORE-V1-E0": "Foundation", …} from the epics file of every product version."""
    names = {}
    for product, path in epics_files(version):
        for m in re.finditer(r"^## (E\d+) · (.+)$", open(path, encoding="utf-8").read(), re.M):
            names[f"{product}-{version}-{m.group(1)}"] = re.sub(r'\s*\(MVP\d "[a-z]"\)|\s*—\s*`llm`', "", m.group(2)).strip()
    return names
