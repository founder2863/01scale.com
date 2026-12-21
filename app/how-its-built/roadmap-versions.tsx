import Link from "next/link";
import { Fragment, type ReactNode } from "react";
import { roadmap as v1 } from "./roadmap-v1";
import RoadmapV1View from "./roadmap-v1-view";
import { roadmap as v2 } from "./roadmap-v2";
import RoadmapV2View from "./roadmap-v2-view";
import { roadmap as v3 } from "./roadmap-v3";
import RoadmapV3View from "./roadmap-v3-view";
import { roadmap as v4 } from "./roadmap-v4";
import RoadmapV4View from "./roadmap-v4-view";
import { roadmap as v5 } from "./roadmap-v5";
import RoadmapV5View from "./roadmap-v5-view";
import { roadmap as v6 } from "./roadmap-v6";
import RoadmapV6View from "./roadmap-v6-view";
import { roadmap as v7 } from "./roadmap-v7";
import RoadmapV7View from "./roadmap-v7-view";
import { roadmap as v8 } from "./roadmap-v8";
import RoadmapV8View from "./roadmap-v8-view";

// The roadmap's versions (Nikhil, 26 Nov 2026): each version is frozen once the next one starts,
// with its own document, script, data and view, so the evolution from one to the next can be
// compared. Each version's page opens with the requirements and constraints it added, and the
// gaps that reviewing it found. The latest version is also the Roadmap tab's own address.

type Version = {
  slug: string;
  label: string;
  title: string;
  status: string;
  adds: readonly string[];
  gaps: readonly string[];
  // Nikhil's decisions and changes that made this version, in brief, for the versions table.
  decisions: readonly string[];
  View: () => ReactNode;
};

export const roadmapVersions: Version[] = [
  {
    slug: "v1",
    label: "v1",
    title: "Dependency, size and value, for a team",
    status: "Frozen 26 Nov 2026",
    adds: v1.version.adds,
    gaps: v1.version.gaps,
    decisions: ["Order the open stories by dependency, size and value.", "Product documentation first; the platform foundation runs alongside.", "A team of 3 engineers and 1 product manager, shown month by month.", "Four estimates per story: product and development work, each without and with Claude Code.", "Spare engineer time goes to spikes on external services."],
    View: RoadmapV1View,
  },
  {
    slug: "v2",
    label: "v2",
    title: "Ready stories in one-week sprints, with a forecast range",
    status: "Frozen 26 Nov 2026",
    adds: v2.version.adds,
    gaps: v2.version.gaps,
    decisions: ["Correction: every module's design documents already exist (v1's first gap was wrong).", "A Definition of Ready: engineers pull only complete stories.", "One-week sprints; a story must fit a sprint, with engineers working on it together.", "At most two rollovers, and dates shown as a likely and a worst-case month.", "The main path of the journey goes first."],
    View: RoadmapV2View,
  },
  {
    slug: "v3",
    label: "v3",
    title: "To live in production and beyond, with realistic rollovers",
    status: "Frozen 26 Nov 2026",
    adds: v3.version.adds,
    gaps: v3.version.gaps,
    decisions: ["A rollover costs half a sprint, not a full one.", "The plan runs to live in production and beyond: a new Go-live and operations epic (E9).", "Engineers' spare time goes to go-live work and extras."],
    View: RoadmapV3View,
  },
  {
    slug: "v4",
    label: "v4",
    title: "The business ready for launch, with the product manager's time filled",
    status: "Frozen 26 Nov 2026",
    adds: v4.version.adds,
    gaps: v4.version.gaps,
    decisions: ["The business is ready before go-live: six product manager epics.", "Go-live strategy, user acceptance testing and security get joint sessions with an engineer.", "Each plan's chart ends when its work does."],
    View: RoadmapV4View,
  },
  {
    slug: "v5",
    label: "v5",
    title: "Two product managers, and what each plan costs",
    status: "Frozen 27 Nov 2026",
    adds: v5.version.adds,
    gaps: v5.version.gaps,
    decisions: ["A second product manager.", "The missing product manager work becomes stories, with a General Counsel epic (E16).", "\"Agent\" means an AI agent.", "Each plan is costed: product and engineering days at $1,000 a day for now."],
    View: RoadmapV5View,
  },
  {
    slug: "v6",
    label: "v6",
    title: "Product work ready two sprints ahead, and no idle months",
    status: "Frozen 28 Nov 2026",
    adds: v6.version.adds,
    gaps: v6.version.gaps,
    decisions: ["Environments and staging are planned with the foundation, not last.", "Business readiness is prepared on staging, not on the finished product.", "Product manager work is ready two sprints ahead; product stories run in sprints and can roll over without limit.", "The cost of a plan adds tokens.", "Product management and cost tooling is part of the plan."],
    View: RoadmapV6View,
  },
  {
    slug: "v7",
    label: "v7",
    title: "Every story in two phases, and the work done so far",
    status: "Frozen 21 Dec 2026",
    adds: v7.version.adds,
    gaps: v7.version.gaps,
    decisions: ["Every story has two sizes, product and engineering; the product phase is ready two sprints before engineering starts.", "The work done so far is shown, week by week, from 9 Nov 2026.", "New stories planned: MCP fundamentals and each service's MCP design, API keys, pre-requisites and more go-live epics.", "Hypercare waits for business readiness as well as go-live.", "Tokens per story come from done stories of the same size, at Claude API prices."],
    View: RoadmapV7View,
  },
  {
    slug: "v8",
    label: "v8",
    title: "The agents that build the platform, planned upfront",
    status: "Current, started 21 Dec 2026",
    adds: v8.version.adds,
    gaps: v8.version.gaps,
    decisions: ["The agent stories open wave 1, before the foundation: the platform is built with them.", "The service template waits for the agent charter, the three reviewers and the builder's agent design.", "Every CxO enablement story is S or XS."],
    View: RoadmapV8View,
  },
];

export const latestRoadmap = roadmapVersions[roadmapVersions.length - 1];

export function findRoadmapVersion(slug: string | undefined) {
  return slug ? roadmapVersions.find((v) => v.slug === slug) : latestRoadmap;
}

// The version documents use **bold** and `code` inline; render just those two.
function inline(text: string): ReactNode {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g).map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) return <strong key={i}>{part.slice(2, -2)}</strong>;
    if (part.startsWith("`") && part.endsWith("`")) return <code key={i}>{part.slice(1, -1)}</code>;
    return <Fragment key={i}>{part}</Fragment>;
  });
}

export function RoadmapVersion({ version }: { version: Version }) {
  const View = version.View;
  return (
    <>
      {/* 01SCALE-V1-E8-21: only the version on screen is open; its Details follow it, collapsed. */}
      <section className="rm-version" aria-labelledby="rm-versions-title">
        <h2 className="group-title" id="rm-versions-title">
          Versions
        </h2>
        <div className="rm-versions-table">
          <table>
            <thead>
              <tr>
                <th scope="col">Version</th>
                <th scope="col">Decisions and changes by Nikhil</th>
              </tr>
            </thead>
            <tbody>
              {[...roadmapVersions].reverse().map((v) => {
                const open = v.slug === version.slug;
                const list = (
                  <ul className="rm-list">
                    {v.decisions.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                );
                return (
                  <Fragment key={v.slug}>
                    <tr aria-current={open ? "page" : undefined}>
                      <th scope="row">
                        {/* One line, "v1: Dependency, size and value, for a team", no status (Nikhil, 30 Nov 2026). */}
                        <Link href={`/how-its-built/roadmap/${v.slug}`} className="rm-version-name">
                          <span className="rm-version-label">{v.label}:</span> {v.title}
                        </Link>
                      </th>
                      <td>
                        {open ? (
                          list
                        ) : (
                          <details className="rm-version-fold">
                            <summary>
                              {v.decisions.length} decisions and changes
                            </summary>
                            {list}
                          </details>
                        )}
                      </td>
                    </tr>
                    {open && (
                      <tr className="rm-version-details">
                        <td colSpan={2}>
                          <details className="cost-more">
                            <summary>Details</summary>
                            <div className="rm-version-grid">
                              <div className="card rm-version-card">
                                <h3 className="card-title">What this version adds</h3>
                                <ul className="rm-list">
                                  {v.adds.map((item) => (
                                    <li key={item}>{inline(item)}</li>
                                  ))}
                                </ul>
                              </div>
                              <div className="card rm-version-card rm-version-gaps">
                                <h3 className="card-title">Gaps found by reviewing it</h3>
                                <ul className="rm-list">
                                  {v.gaps.map((item) => (
                                    <li key={item}>{inline(item)}</li>
                                  ))}
                                </ul>
                              </div>
                            </div>
                          </details>
                        </td>
                      </tr>
                    )}
                  </Fragment>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      <View />
    </>
  );
}
