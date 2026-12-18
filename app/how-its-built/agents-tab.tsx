import Link from "next/link";
import { marked } from "marked";
import { agents, backlogRulesHref, uxRulesHref } from "./agents";
import { agentsDesign } from "./agents-design.generated";
import { articleHref, articles } from "./articles";

// The Agents tab (01SCALE-V1-E19-12): the article, the framework, one card per V1 agent and the register
// of every use of a model. Cards, scales and register come from agentsDesign, generated from
// docs/01scale/v1/AGENTS.md and the agents' design stories by `npm run site:data` (AC5): change those,
// never this page's data.

const REPO = "https://github.com/founder2863/01scale.com/blob/main";
const article = articles.find((item) => item.tab === "agents");

// Table cells and card lines are Markdown from the repository's own documents, so they are trusted.
const inline = (text: string) => marked.parseInline(text, { async: false }) as string;

type Table = { readonly header: readonly string[]; readonly rows: readonly (readonly string[])[] };

function MdTable({ table, caption }: { table: Table; caption: string }) {
  return (
    <div className="table-scroll agents-table">
      <table>
        <caption className="visually-hidden">{caption}</caption>
        <thead>
          <tr>
            {table.header.map((cell) => (
              <th key={cell} scope="col" dangerouslySetInnerHTML={{ __html: inline(cell) }} />
            ))}
          </tr>
        </thead>
        <tbody>
          {table.rows.map((row) => (
            <tr key={row.join("|")}>
              {row.map((cell, i) => (
                <td key={i} dangerouslySetInnerHTML={{ __html: inline(cell) }} />
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const shortName = (name: string) => name.split(",")[0].replace(/^The /, "");

// AC3's chart: every agent placed on capability (rows) against its highest autonomy (columns).
function MaturityGrid() {
  const levels = [4, 3, 2, 1, 0];
  const autonomy = [0, 1, 2, 3, 4];
  return (
    <div className="table-scroll agents-grid">
      <table>
        <caption>Each agent by capability and its highest autonomy for any action</caption>
        <thead>
          <tr>
            <th scope="col">Capability ↓ · Autonomy →</th>
            {autonomy.map((a) => (
              <th key={a} scope="col">
                A{a} {agentsDesign.autonomy.rows[a][1]}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {levels.map((c) => (
            <tr key={c}>
              <th scope="row">
                C{c} {agentsDesign.capability.rows[c][1]}
              </th>
              {autonomy.map((a) => {
                const here = agentsDesign.cards.filter((card) => card.capability === c && card.highestAutonomy === a);
                return (
                  <td key={a}>
                    {here.map((card) => (
                      <a key={card.id} className="grid-agent" href={`#${card.id}`}>
                        {shortName(card.name)}
                      </a>
                    ))}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function Runs({ card }: { card: (typeof agentsDesign.cards)[number] }) {
  if (card.runs.length) {
    return (
      <dd>
        {card.runs.length} {card.runs.length === 1 ? "run" : "runs"}:{" "}
        {card.runs.map((run, i) => (
          <span key={run.href}>
            {i > 0 && ", "}
            <a href={run.href}>{run.name}</a>
          </span>
        ))}
        . Its findings and what each cost are not counted apart in the ledger yet.
      </dd>
    );
  }
  return <dd>{card.runsNote ?? "Not run yet."}</dd>;
}

export function AgentsTab() {
  const d = agentsDesign;
  return (
    <section id="agents">
      <h2 className="group-title">
        Agents <span className="status">In use</span>
      </h2>
      <p className="note">
        What counts as an agent, how far each one may act on its own, and every agent I use or have designed,
        rated by the same rules. Everything below is generated from the{" "}
        <a href={d.source}>agent framework</a> and each agent&apos;s design story.
      </p>

      {article && (
        <ul className="mistake-list lesson-list">
          <li>
            <Link className="card mistake-card" href={articleHref(article)}>
              <span className="card-title">{article.title}</span>
              <span className="mistake-cost">Article · {article.published}</span>
              <span className="mistake-more">Read the article →</span>
            </Link>
          </li>
        </ul>
      )}

      <h3 className="section-subtitle">What an agent is</h3>
      <MdTable table={d.definition} caption="What an agent is, and what it is not" />

      <div className="lesson-body agents-framework">
        <details className="lesson-section">
          <summary>
            <h2>Capability: what the agent can do (C0 to C4)</h2>
          </summary>
          <div>
            <MdTable table={d.capability} caption="Capability scale" />
          </div>
        </details>
        <details className="lesson-section">
          <summary>
            <h2>Autonomy: what the person does (A0 to A4), set per action</h2>
          </summary>
          <div>
            <MdTable table={d.autonomy} caption="Autonomy scale" />
          </div>
        </details>
        <details className="lesson-section">
          <summary>
            <h2>The ceiling: risk decides how far each action may go</h2>
          </summary>
          <div>
            <ul>
              {d.questions.map((q) => (
                <li key={q}>{q}</li>
              ))}
            </ul>
            <MdTable table={d.ceiling} caption="Usual ceiling by kind of action" />
            <p dangerouslySetInnerHTML={{ __html: inline(d.exception) }} />
          </div>
        </details>
      </div>

      <h3 className="section-subtitle">Every agent, rated</h3>
      <MaturityGrid />
      <ul className="skill-grid agent-cards">
        {d.cards.map((card) => (
          <li key={card.id} id={card.id}>
            <article className="skill-card">
              <h3>
                {card.name}
                <span className="status">{card.status}</span>
              </h3>
              <code>{card.id}</code>
              <p>{card.persona}</p>
              <dl>
                <dt>Will do</dt>
                <dd>{card.willDo}</dd>
                <dt>Will never do</dt>
                <dd>{card.willNever}</dd>
                <dt>
                  Capability C{card.capability} · highest autonomy A{card.highestAutonomy}
                </dt>
                <dd>{card.maturity}</dd>
                <dt>Limits enforced in code</dt>
                <dd>{card.limits}</dd>
                <dt>To move up</dt>
                <dd>{card.moveUp}</dd>
                <dt>Success measure</dt>
                <dd>{card.success}</dd>
                <dt>Runs</dt>
                <Runs card={card} />
              </dl>
              <p className="agent-links">
                <a href={card.designHref}>Design story →</a>
                {card.build && <a href={card.designHref}>Build story {card.build} →</a>}
                {card.agentFiles.map((file) => (
                  <a key={file.id} href={file.href}>
                    Agent file {file.id} →
                  </a>
                ))}
              </p>
            </article>
          </li>
        ))}
      </ul>

      <h3 className="section-subtitle">Agent or not: every use of a model in the designs</h3>
      <p className="note">
        A model call inside a fixed workflow is not an agent, and neither is the workflow around it. Each row is
        rated on the same scales; &quot;—&quot; means the step takes no action of its own.
      </p>
      <div className="lesson-body agents-framework">
        {d.register.map((group) => (
          <details className="lesson-section" key={group.title}>
            <summary>
              <h2>{group.title}</h2>
            </summary>
            <div>
              {group.note && <p className="note" dangerouslySetInnerHTML={{ __html: inline(group.note) }} />}
              <MdTable table={group} caption={group.title} />
            </div>
          </details>
        ))}
      </div>

      <h3 className="section-subtitle">The agent files in this repository</h3>
      <ul className="skill-grid">
        {agents.map((agent) => (
          <li key={agent.id}>
            <article className="skill-card">
              <h3>
                {agent.name}
                <span className="status">{agent.kind}</span>
              </h3>
              <code>{agent.id}</code>
              <p>{agent.job}</p>
              <dl>
                <dt>Reads</dt>
                <dd>{agent.reads}</dd>
                <dt>Produces</dt>
                <dd>{agent.makes}</dd>
              </dl>
              <a href={agent.href}>Read the agent →</a>
            </article>
          </li>
        ))}
      </ul>
      <p className="note section-footnote">
        The backlog reviewers share one <a href={backlogRulesHref}>backlog review checklist</a>, and the UX
        reviewer follows the <a href={uxRulesHref}>UX review checklist</a>. <a href={`${REPO}/docs/01scale/v1/AGENTS.md`}>The full framework and register</a>.
      </p>
    </section>
  );
}
