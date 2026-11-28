"""Products, versions and epics files, shared by the cost scripts (naming rules: CORE-V1-E0-55).

Every product version has one epics file in docs/<product>/v<N>/EPICS.md. Story IDs are
<PRODUCT>-V<N>-E<epic>-<NN>; the old IDs (MVP1-E3-02) are translated with docs/process/id-map.json,
for data written before the rename (roadmap v1 to v6, frozen).
"""
import json
import re

ID_MAP = "docs/process/id-map.json"
# Product order on the cost tables: the lowest layer first.
PRODUCTS = ["CORE", "SVC", "DOCFLOW", "01SCALE", "AUTOREP"]
EPICS_FILES = {
    ("CORE", "V1"): "docs/platform/core/v1/EPICS.md",
    ("SVC", "V1"): "docs/services/v1/EPICS.md",
    ("DOCFLOW", "V1"): "docs/apps/docflow/v1/EPICS.md",
    ("01SCALE", "V1"): "docs/01scale/v1/EPICS.md",
    ("AUTOREP", "V1"): "docs/apps/autorep/v1/EPICS.md",
}
EPIC_ID = re.compile(r"^([0-9A-Z]+)-(V\d+)-E(\d+)")

_map = None


def new_id(old):
    """Today's ID for an ID written before the rename; an ID that is already new is returned as it is."""
    global _map
    if _map is None:
        _map = json.load(open(ID_MAP, encoding="utf-8"))
    return _map["stories"].get(old) or _map["epics"].get(old) or old


def epic_of(story_id):
    """CORE-V1-E0-07 -> CORE-V1-E0."""
    m = EPIC_ID.match(story_id)
    return f"{m.group(1)}-{m.group(2)}-E{m.group(3)}" if m else None


def epic_sort_key(epic):
    m = EPIC_ID.match(epic)
    return (PRODUCTS.index(m.group(1)) if m.group(1) in PRODUCTS else 99, m.group(2), int(m.group(3)))


def epic_names(version="V1"):
    """{"CORE-V1-E0": "Foundation", …} from the epics file of every product version."""
    names = {}
    for (product, v), path in EPICS_FILES.items():
        if v != version:
            continue
        for m in re.finditer(r"^## (E\d+) · (.+)$", open(path, encoding="utf-8").read(), re.M):
            names[f"{product}-{v}-{m.group(1)}"] = re.sub(r'\s*\(MVP\d "[a-z]"\)|\s*—\s*`llm`', "", m.group(2)).strip()
    return names
