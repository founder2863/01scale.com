import Link from "next/link";
import type { ReactNode } from "react";
import { SERVICE_ORDER, SERVICES, serviceHref, type ServiceKey } from "./apps";
import { metrics } from "./metrics.generated";

// The Metrics section (01SCALE-V1-E0-27): DocFlow's north star and app metrics, and each service's
// metrics. Content comes from scripts/site/metrics.py through `npm run site:data`.

const REPO = "https://github.com/founder2863/01scale.com/blob/main";
const STORY_DOCS: Record<string, string> = {
  DOCFLOW: "docs/apps/docflow/v1/EPICS.md",
  EXTRACTION: "docs/services/extraction/v1/EPICS.md",
  REVIEW: "docs/services/review/v1/EPICS.md",
  CORE: "docs/platform/core/shared/v1/EPICS.md",
  "01SCALE": "docs/01scale/v1/EPICS.md",
};

type Basis = keyof typeof metrics.basis;
type Metric = { id: string; name: string; definition: string; target: string; source: string; stories: readonly string[] };
type Group = { title: string; basis: readonly string[]; metrics: readonly Metric[] };

function rich(text: string): ReactNode {
  return text.split("`").map((part, index) => (index % 2 === 1 ? <code key={index}>{part}</code> : part));
}

function StoryLinks({ stories }: { stories: readonly string[] }) {
  return (
    <>
      {stories.map((story, index) => {
        const doc = STORY_DOCS[story.split("-")[0]];
        return (
          <span key={story}>
            {index > 0 && ", "}
            {doc ? (
              <a href={`${REPO}/${doc}`}>
                <code>{story}</code>
              </a>
            ) : (
              <code>{story}</code>
            )}
          </span>
        );
      })}
    </>
  );
}

function StatusNote() {
  return (
    <p className="note metrics-status">
      <span className="status">{metrics.label}</span> {metrics.status} {metrics.privacy}
    </p>
  );
}

function MetricGroup({ group, heading = "h3" }: { group: Group; heading?: "h3" | "h4" }) {
  const Heading = heading;
  return (
    <div className="metric-group">
      <Heading>{group.title}</Heading>
      <p className="note">
        Based on:{" "}
        {group.basis.map((key, index) => {
          const basis = metrics.basis[key as Basis];
          return (
            <span key={key}>
              {index > 0 && "; "}
              <a href={basis.url}>{basis.name}</a>
            </span>
          );
        })}
        .
      </p>
      <ul className="metric-list">
        {group.metrics.map((metric) => (
          <li key={metric.id} className="metric">
            <p className="metric-name">
              <span className="metric-id">{metric.id}</span> {metric.name}
            </p>
            <p className="metric-definition">{rich(metric.definition)}</p>
            <dl className="metric-facts">
              <div>
                <dt>Target</dt>
                <dd>{metric.target}</dd>
              </div>
              <div>
                <dt>Target from</dt>
                <dd>{metric.source}</dd>
              </div>
              <div>
                <dt>Actual</dt>
                <dd>Coming Soon...</dd>
              </div>
              <div>
                <dt>Built by</dt>
                <dd>
                  <StoryLinks stories={metric.stories} />
                </dd>
              </div>
            </dl>
          </li>
        ))}
      </ul>
    </div>
  );
}

export function hasServiceMetrics(service: string): service is ServiceKey {
  return service in metrics.services;
}

// One service's metrics, with the health metrics every service shares.
export function ServiceMetrics({ service, withStatus = true }: { service: ServiceKey; withStatus?: boolean }) {
  const entry = metrics.services[service];
  return (
    <>
      {withStatus && <StatusNote />}
      {entry.groups.map((group) => (
        <MetricGroup key={group.title} group={group} />
      ))}
      <MetricGroup group={metrics.health} />
      <p className="doc-link">
        <a href={`${REPO}/docs/services/${service}/v1/METRICS.md`}>{entry.name} metrics on GitHub →</a>
      </p>
    </>
  );
}

// DocFlow's Metrics section: the north star and why, the app's own metrics, then every service's.
export function DocflowMetrics() {
  const star = metrics.docflow.northStar;
  return (
    <>
      <StatusNote />
      <section id="north-star" className="card north-star">
        <p className="eyebrow">North star</p>
        <h3>{star.name}</h3>
        <p>{star.definition}</p>
        <dl className="metric-facts">
          <div>
            <dt>Target</dt>
            <dd>{star.target}</dd>
          </div>
          <div>
            <dt>Target from</dt>
            <dd>{star.source}</dd>
          </div>
          <div>
            <dt>Actual</dt>
            <dd>Coming Soon...</dd>
          </div>
          <div>
            <dt>Built by</dt>
            <dd>
              <StoryLinks stories={star.stories} />
            </dd>
          </div>
        </dl>
        <h4>What a north star is</h4>
        <p>
          {star.what} Based on the <a href={metrics.basis["north-star"].url}>{metrics.basis["north-star"].name}</a>.
        </p>
        <h4>Why this one</h4>
        <ul className="plain-list">
          {star.why.map(([title, text]) => (
            <li key={title}>
              <strong>{title}.</strong> {text}
            </li>
          ))}
        </ul>
      </section>

      <h3 className="metrics-heading">App metrics</h3>
      {metrics.docflow.groups.map((group) => (
        <MetricGroup key={group.title} group={group} heading="h4" />
      ))}

      <h3 className="metrics-heading">Service metrics</h3>
      <p className="note">
        Each service DocFlow is built on owns its metrics, whichever app uses it. Health (H1 to H3) applies to
        every service and is shown once, at the end.
      </p>
      {SERVICE_ORDER.filter(hasServiceMetrics).map((service) => (
        <details key={service} className="metric-service">
          <summary>
            {SERVICES[service].name}
            <span className="note"> · {metrics.services[service].groups.flatMap((g) => g.metrics).length} metrics</span>
          </summary>
          {metrics.services[service].groups.map((group) => (
            <MetricGroup key={group.title} group={group} heading="h4" />
          ))}
          <p className="doc-link">
            <Link href={serviceHref(service)}>{SERVICES[service].name} service page →</Link>
          </p>
        </details>
      ))}
      <MetricGroup group={metrics.health} heading="h4" />

      <h3 className="metrics-heading">New stories these metrics need</h3>
      <ul className="plain-list">
        {metrics.newStories.map(([id, title, why]) => (
          <li key={id}>
            <StoryLinks stories={[id]} /> {title}: {why}
          </li>
        ))}
      </ul>
      <p className="doc-link">
        <a href={`${REPO}/docs/apps/docflow/v1/METRICS.md`}>DocFlow metrics on GitHub →</a>
      </p>
    </>
  );
}

// What a module page's Metrics section shows: DocFlow's for the DocFlow module, its service's for a
// V1 service module, nothing yet (Coming Soon...) for a V2 module.
export function metricsFor(product: { service: string; group: string }): "docflow" | ServiceKey | null {
  if (product.group !== "MVP1") return null;
  if (product.service === "DocFlow app") return "docflow";
  const key = SERVICE_ORDER.find((k) => product.service.split(" and ").includes(SERVICES[k].name));
  return key && hasServiceMetrics(key) ? key : null;
}

export function ModuleMetrics({ product }: { product: { service: string; group: string } }) {
  const target = metricsFor(product);
  if (!target) return null;
  if (target === "docflow") return <DocflowMetrics />;
  return (
    <>
      <p className="note">
        Metrics are kept per service. This module is part of {SERVICES[target].name}, so these are{" "}
        {SERVICES[target].name}&apos;s.
      </p>
      <ServiceMetrics service={target} />
    </>
  );
}
