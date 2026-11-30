// The Total Cost tab's tables at the epic level (Nikhil on PR #363): each builder turns the
// generated data (costs.ts, total-cost.ts) into product groups of epic rows, each epic with its
// stories, a subtotal per group, any extra rows and the total, as text for <EpicTable>.

import { costs } from "./costs";
import { totalCost } from "./total-cost";
import { groupByEpic } from "./epic-groups";
import type { EpicTableGroup, EpicTableRow } from "./epic-table";

const epicNames = { ...(costs.epicNames as Record<string, string>), ...(totalCost.epicNames as Record<string, string>) };

function epicLabel(epic: string) {
  const name = epicNames[epic];
  return name && name !== epic ? (epic.includes("-") ? `${epic} · ${name}` : name) : epic;
}

function usd(value: number | null) {
  return value === null ? "pending" : `$${value.toFixed(2)}`;
}
function mtok(value: number) {
  return `${(value / 1_000_000).toFixed(1)}M`;
}
function num(value: number) {
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}
function dollars(value: number) {
  return `$${Math.round(value).toLocaleString("en-US")}`;
}
function daysText(value: number) {
  return value ? `${num(value)} day${value === 1 ? "" : "s"}` : "—";
}

// A story's two sizes (CORE-V1-E8-18), "product M · engineering S", as one cell per phase:
// "M · 8 days", or "—" when the story has no work in that phase.
const DAYS: Record<string, number> = { XS: 1, S: 3, M: 8, L: 15 };
export function effort(size: string, phase: "product" | "engineering") {
  const m = size.match(new RegExp(`${phase} (XS|S|M|L|none)`));
  if (!m || m[1] === "none") return "—";
  return `${m[1]} · ${DAYS[m[1]]} day${DAYS[m[1]] === 1 ? "" : "s"}`;
}

/** Build groups of epics from items, given how to read an item's epic, label and cells, and how to sum them. */
function build<T>(
  items: T[],
  epicOf: (x: T) => string,
  story: (x: T) => EpicTableRow,
  sum: (xs: T[]) => string[],
): { groups: EpicTableGroup[]; other: T[] } {
  const { groups, other } = groupByEpic(items, epicOf);
  return {
    other,
    groups: groups.map((g) => ({
      id: g.id,
      label: g.label,
      epics: g.epics.map((e) => ({ key: e.epic, label: epicLabel(e.epic), cells: sum(e.items), stories: e.items.map(story) })),
      subtotal: sum(g.epics.flatMap((e) => e.items)),
    })),
  };
}

type TokenStory = (typeof costs.stories)[number];

/** Actuals · Tokens, by epic: Product and Engineering tokens and cost, and the total. */
export function tokensByEpic() {
  const stories = costs.stories as readonly TokenStory[];
  const sum = (xs: readonly TokenStory[]) => {
    const pt = xs.reduce((a, s) => a + s.productTokens, 0);
    const et = xs.reduce((a, s) => a + s.engineeringTokens, 0);
    return [
      pt ? mtok(pt) : "—",
      pt ? usd(xs.reduce((a, s) => a + s.productCost, 0)) : "—",
      et ? mtok(et) : "—",
      et ? usd(xs.reduce((a, s) => a + s.engineeringCost, 0)) : "—",
      usd(xs.reduce((a, s) => a + (s.totalCost ?? 0), 0)) + (xs.some((s) => s.pending) ? " + pending" : ""),
    ];
  };
  // A story built together with others in one ledger entry shows its share, marked (Nikhil on PR #363).
  // The note goes on its own line under the story's name (Nikhil on PR #363).
  const note = (s: TokenStory) => {
    if (!s.sharedFrom?.length) return undefined;
    // A range ("01SCALE-V1-E0-22 to 01SCALE-V1-E0-30") stays whole; a list names the other stories.
    const others = [...new Set(s.sharedFrom.flatMap((entry) => (entry.includes(" to ") ? [entry] : entry.split(", "))))].filter((id) => id !== s.key);
    return `Built with ${others.join(", ")}; cost shared by size`;
  };
  const { groups, other } = build([...stories], (s) => s.epic, (s) => ({ key: s.key, label: s.name, note: note(s), cells: sum([s]) }), sum);
  const sc = costs.scaffoldingBySide;
  const extra: EpicTableRow[] = [
    ...(other.length ? [{ key: "other", label: "V2 stories", cells: sum(other) }] : []),
    {
      key: "scaffolding",
      label: "Pre-requisites: scaffolding, not tied to a story (tool overhead included)",
      cells: [mtok(sc.product.tokens), usd(sc.product.cost), mtok(sc.engineering.tokens), usd(sc.engineering.cost), usd(sc.product.cost + sc.engineering.cost)],
    },
  ];
  const t = costs.totalsBySide;
  return {
    columns: ["Product tokens", "Product cost", "Engineering tokens", "Engineering cost", "Total cost"],
    groups,
    extra,
    total: [mtok(t.product.tokens), usd(t.product.cost), mtok(t.engineering.tokens), usd(t.engineering.cost), usd(costs.totals.cost)],
  };
}

type Built = (typeof totalCost.soFar.built)[number];

/** Actuals · A human team, by epic: product and engineering effort, and the human cost. */
export function humanByEpic() {
  const built = totalCost.soFar.built as readonly Built[];
  const sum = (xs: readonly Built[]) => [
    daysText(xs.reduce((a, s) => a + s.productDays, 0)),
    daysText(xs.reduce((a, s) => a + s.devDays, 0)),
    dollars(xs.reduce((a, s) => a + s.cost, 0)),
  ];
  const { groups } = build(
    [...built],
    (s) => s.epic,
    (s) => ({ key: s.id, label: `${s.id} ${s.title}`, cells: [effort(s.size, "product"), effort(s.size, "engineering"), dollars(s.cost)] }),
    sum,
  );
  return {
    columns: ["Product effort", "Engineering effort", "Human cost"],
    groups,
    total: [daysText(totalCost.soFar.productDays), daysText(totalCost.soFar.devDays), dollars(totalCost.soFar.humanCost)],
  };
}

type Planned = (typeof totalCost.projected.byStory)[number];

/** Projected · by epic: product and engineering effort, without and with Claude Code, and the tokens. */
export function projectedByEpic() {
  const rows = totalCost.projected.byStory as readonly Planned[];
  const phaseDays = (s: Planned, phase: "product" | "engineering") => {
    const m = s.size.match(new RegExp(`${phase} (XS|S|M|L|none)`));
    return m && m[1] !== "none" ? DAYS[m[1]] : 0;
  };
  const sum = (xs: readonly Planned[]) => [
    daysText(xs.reduce((a, s) => a + phaseDays(s, "product"), 0)),
    daysText(xs.reduce((a, s) => a + phaseDays(s, "engineering"), 0)),
    dollars(xs.reduce((a, s) => a + s.without, 0)),
    dollars(xs.reduce((a, s) => a + s.with, 0)),
    usd(xs.reduce((a, s) => a + s.tokens, 0)),
  ];
  const { groups } = build(
    [...rows],
    (s) => s.epic,
    (s) => ({
      key: s.id,
      label: `${s.id} ${s.title}`,
      cells: [effort(s.size, "product"), effort(s.size, "engineering"), dollars(s.without), dollars(s.with), usd(s.tokens)],
    }),
    sum,
  );
  return {
    columns: ["Product effort", "Engineering effort", "Without Claude Code", "With Claude Code", "Of which tokens"],
    groups,
    total: sum(rows),
  };
}
