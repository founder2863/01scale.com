// The product groups every cost table rolls up to (Nikhil on PR #363): one row per epic, the
// epics grouped by product. Services keep each service's epics together, in service order, with
// no heading per service. An epic belongs to the group of its product prefix (CORE-V1-E0-55).

export type GroupId = "CORE" | "SERVICES" | "DOCFLOW" | "AUTOREP" | "01SCALE";

export const GROUPS: { id: GroupId; label: string; prefixes: string[] }[] = [
  { id: "CORE", label: "Platform Core", prefixes: ["CORE", "GATEWAY", "SERVICEKIT"] },
  { id: "SERVICES", label: "Services", prefixes: ["SVC", "IDENTITY", "UPLOAD", "EXTRACTION", "REVIEW", "PAYMENT", "DELIVERY"] },
  { id: "DOCFLOW", label: "DocFlow", prefixes: ["DOCFLOW"] },
  { id: "AUTOREP", label: "AutoRep", prefixes: ["AUTOREP"] },
  { id: "01SCALE", label: "01scale", prefixes: ["01SCALE"] },
];

/** The group of an epic key ("IDENTITY-V1-E1", or "AUTOREP" for AutoRep's single row), or null. */
export function groupOf(epic: string): GroupId | null {
  const prefix = epic.split("-")[0];
  return GROUPS.find((g) => g.prefixes.includes(prefix))?.id ?? null;
}

/** Sort key inside a group: the product's place in the group, then the version and epic number. */
export function epicOrder(epic: string): [number, number, number] {
  const [prefix, version, number] = epic.split("-");
  const group = GROUPS.find((g) => g.prefixes.includes(prefix));
  return [group ? group.prefixes.indexOf(prefix) : 99, Number((version ?? "V0").slice(1)) || 0, Number((number ?? "E0").slice(1)) || 0];
}

export function compareEpics(a: string, b: string) {
  const x = epicOrder(a);
  const y = epicOrder(b);
  return x[0] - y[0] || x[1] - y[1] || x[2] - y[2];
}

/** Items grouped by product group, then by epic, both in order. Items whose epic is in no group are returned apart. */
export function groupByEpic<T>(items: T[], epicOf: (item: T) => string) {
  const groups = GROUPS.map((g) => ({ ...g, epics: [] as { epic: string; items: T[] }[] }));
  const other: T[] = [];
  for (const item of items) {
    const epic = epicOf(item);
    const gid = groupOf(epic);
    const group = groups.find((g) => g.id === gid);
    if (!group) {
      other.push(item);
      continue;
    }
    let row = group.epics.find((e) => e.epic === epic);
    if (!row) {
      row = { epic, items: [] };
      group.epics.push(row);
    }
    row.items.push(item);
  }
  for (const g of groups) g.epics.sort((a, b) => compareEpics(a.epic, b.epic));
  return { groups: groups.filter((g) => g.epics.length > 0), other };
}
