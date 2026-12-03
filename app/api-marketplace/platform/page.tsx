import type { Metadata } from "next";
import Link from "next/link";
import { apiGroups } from "../../apis/endpoints";
import MarketplaceTabs from "../tabs";

export const metadata: Metadata = {
  title: "01scale Platform APIs — API Marketplace — 01scale",
  description:
    "The 01scale platform services as API products: what each does, who uses it, its endpoints, its MCP tools, and how it would be metered.",
};

// Level 2 (01SCALE-V1-E0-58): the 01scale platform's own services as marketplace listings.
// Endpoint counts come from app/apis/endpoints.ts (the stories' API design). The meters are a draft
// for the Monetization story (01SCALE-V1-E0-28) and are marked so on the page.
type Listing = {
  epic: string;
  name: string;
  href: string;
  job: string;
  buyers: string;
  meter: string;
  evolves: string;
};

const listings: Listing[] = [
  {
    epic: "identity",
    name: "Identity",
    href: "/products/services/identity",
    job: "Sign people in, issue short-lived access tokens, manage API keys for agents.",
    buyers: "Every app on the platform; agents acting for a user",
    meter: "Per monthly active user",
    evolves: "V1 on AWS Cognito through OIDC → V2 hand-built passkeys and magic links, same contract",
  },
  {
    epic: "upload",
    name: "Upload",
    href: "/products/services/upload",
    job: "Take a file safely: presigned upload, type and size checks, private storage.",
    buyers: "Any app that takes documents from people",
    meter: "Per GB stored a month",
    evolves: "V1 single document → V2 several documents per job",
  },
  {
    epic: "extraction",
    name: "LLM Extraction",
    href: "/products/services/extraction",
    job: "Turn a document into structured data with a confidence score per field, checked against a schema.",
    buyers: "Document-heavy apps: invoices, orders, claims",
    meter: "Per page extracted; a free daily quota for a person's own jobs",
    evolves: "V1 Claude API in TypeScript → V2 Python orchestrator on Lambda, same API",
  },
  {
    epic: "review",
    name: "Human Review",
    href: "/products/services/review",
    job: "Route low-confidence fields to a person, record the correction, feed it back to evals.",
    buyers: "Any app that cannot trust a model blindly",
    meter: "Per field reviewed",
    evolves: "V1 rule-based routing → V2 LLM-as-judge decides what a person sees",
  },
  {
    epic: "payment",
    name: "Payment",
    href: "/products/services/payment",
    job: "Charge for a job with Stripe Checkout; webhooks verified; a human in the loop for every payment.",
    buyers: "Apps that sell per use",
    meter: "Percentage of payment volume",
    evolves: "V1 Checkout → V2 saved payment methods",
  },
  {
    epic: "delivery",
    name: "Delivery",
    href: "/products/services/delivery",
    job: "Deliver results by download link and email (JSON, CSV), with an audit trail.",
    buyers: "Any app that hands a result back to a person or a system",
    meter: "Per delivery",
    evolves: "V1 email and download → V2 SMS and push",
  },
  {
    epic: "gateway",
    name: "Gateway",
    href: "/platform/core/gateway",
    job: "One front door: routes /api/{service}, swaps a cookie or API key for an access token, combines every MCP server at /api/mcp.",
    buyers: "Every client: the site, the apps, partners and agents",
    meter: "Included: it is how the others are reached",
    evolves: "Same contract as services are added",
  },
];

const count = (epic: string) => apiGroups.find((g) => g.epic === epic)?.endpoints.length ?? 0;
const shared = count("platform");
const total = apiGroups.reduce((sum, g) => sum + g.endpoints.length, 0);

const plans = [
  { plan: "Sandbox", who: "Anyone with an account", what: "Mock data, every endpoint and MCP tool, rate limited. No payment." },
  { plan: "Pay as you go", who: "Developers and small apps", what: "Production keys, the meters on each listing, a monthly free allowance." },
  { plan: "App partner", who: "Apps built on the platform, like DocFlow", what: "Several services in one agreement, one bill, a shared quota." },
];

const firstCall = [
  "Sign in and create an API key (Identity).",
  "Read the service's OpenAPI contract at /api/{service}/v1/openapi.json.",
  "Call it through the gateway with the key, or connect an agent to /api/mcp.",
  "Every write takes an idempotency key; every error is problem+json with a stable code.",
];

export default function PlatformMarketplace() {
  return (
    <>
      <section className="hero hero-small">
        <div className="container">
          <p className="eyebrow">API Marketplace · My platform</p>
          <h1>01scale Platform APIs</h1>
          <p className="lead">
            Each 01scale service is a product with its own API, MCP tools, version and owner. Apps like DocFlow
            are assembled from them; partners and AI agents can use the same APIs directly.
          </p>
          <p className="hero-meta">
            <span>{listings.length - 1} services + gateway</span>
            <span>{total} endpoints designed</span>
            <span>An MCP server per service</span>
          </p>
        </div>
      </section>

      <div className="container">
        <MarketplaceTabs current="/api-marketplace/platform" />
      </div>

      <div className="container content">
        <p className="note">
          <strong>Status, honestly:</strong> every endpoint below is designed in its story and none is built yet.
          The meters are my draft for the Monetization story (01SCALE-V1-E0-28), not decided prices.
        </p>

        <h2>The catalogue</h2>
        <div className="mp-layers">
          {listings.map((l) => (
            <section className="mp-layer" key={l.epic}>
              <span className="mp-layer-number">
                {count(l.epic)} ENDPOINTS{l.epic !== "gateway" ? ` + ${shared} SHARED` : ""} · MCP
              </span>
              <h3>
                <Link href={l.href}>{l.name}</Link>
              </h3>
              <p>{l.job}</p>
              <ul>
                <li>
                  <strong>For:</strong> {l.buyers}
                </li>
                <li>
                  <strong>Meter (draft):</strong> {l.meter}
                </li>
                <li>
                  <strong>Evolves:</strong> {l.evolves}
                </li>
              </ul>
              <div className="mp-chips">
                <span className="chip">/api/{l.epic === "gateway" ? "{service}" : l.epic}/v1</span>
                <span className="chip chip-pending">Designed</span>
              </div>
            </section>
          ))}
        </div>

        <h2>Plans (draft)</h2>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Plan</th>
                <th>For</th>
                <th>What it includes</th>
              </tr>
            </thead>
            <tbody>
              {plans.map((p) => (
                <tr key={p.plan}>
                  <th>{p.plan}</th>
                  <td>{p.who}</td>
                  <td>{p.what}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2>First call, for a person or an agent</h2>
        <ol>
          {firstCall.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ol>
        <p>
          Every endpoint, by service: <Link href="/apis">the API index</Link>. How the services fit together:{" "}
          <Link href="/platform/architecture">Platform Architecture</Link>.
        </p>
      </div>
    </>
  );
}
