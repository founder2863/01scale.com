"use client";

import { Fragment, useState } from "react";

// A cost table at the epic level (Nikhil on PR #363): product group headings, one row per epic
// that opens to show its stories, a subtotal per group, then any extra rows and the total. The
// cells arrive as text, worked out on the server from the generated data.

export type EpicTableRow = { key: string; label: string; note?: string; cells: string[] };
export type EpicTableEpic = EpicTableRow & { stories: EpicTableRow[] };
export type EpicTableGroup = { id: string; label: string; epics: EpicTableEpic[]; subtotal: string[] };

export function EpicTable({
  columns,
  groups,
  extra = [],
  total,
}: {
  columns: string[];
  groups: EpicTableGroup[];
  extra?: EpicTableRow[];
  total: string[];
}) {
  const [open, setOpen] = useState<Record<string, boolean>>({});
  const span = columns.length + 1;
  return (
    <table className="cost-table cost-table-small epic-table">
      <thead>
        <tr>
          <th scope="col">Epic</th>
          {columns.map((c) => (
            <th scope="col" key={c}>
              {c}
            </th>
          ))}
        </tr>
      </thead>
      {groups.map((g) => (
        <tbody key={g.id}>
          <tr className="epic-group">
            <th scope="colgroup" colSpan={span}>
              {g.label}
            </th>
          </tr>
          {g.epics.map((e) => {
            const isOpen = !!open[e.key];
            return (
              <Fragment key={e.key}>
                <tr className="epic-row">
                  <th scope="row">
                    <button
                      type="button"
                      className="epic-toggle"
                      aria-expanded={isOpen}
                      onClick={() => setOpen((o) => ({ ...o, [e.key]: !o[e.key] }))}
                    >
                      <span aria-hidden="true">{isOpen ? "▾" : "▸"}</span> {e.label}{" "}
                      <span className="epic-count">
                        · {e.stories.length} {e.stories.length === 1 ? "story" : "stories"}
                      </span>
                    </button>
                  </th>
                  {e.cells.map((c, i) => (
                    <td key={i} data-label={columns[i]}>
                      {c}
                    </td>
                  ))}
                </tr>
                {isOpen &&
                  e.stories.map((s) => (
                    <tr key={s.key} className="epic-story">
                      <th scope="row">
                        {s.label}
                        {s.note && <span className="epic-note">{s.note}</span>}
                      </th>
                      {s.cells.map((c, i) => (
                        <td key={i} data-label={columns[i]}>
                          {c}
                        </td>
                      ))}
                    </tr>
                  ))}
              </Fragment>
            );
          })}
          <tr className="epic-subtotal">
            <th scope="row">{g.label} total</th>
            {g.subtotal.map((c, i) => (
              <td key={i} data-label={columns[i]}>
                {c}
              </td>
            ))}
          </tr>
        </tbody>
      ))}
      <tfoot>
        {extra.map((r) => (
          <tr key={r.key}>
            <th scope="row">{r.label}</th>
            {r.cells.map((c, i) => (
              <td key={i} data-label={columns[i]}>
                {c}
              </td>
            ))}
          </tr>
        ))}
        <tr>
          <th scope="row">Total</th>
          {total.map((c, i) => (
            <td key={i} data-label={columns[i]}>
              {c}
            </td>
          ))}
        </tr>
      </tfoot>
    </table>
  );
}
