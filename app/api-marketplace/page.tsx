import type { Metadata } from "next";
import Link from "next/link";
import MarketplaceTabs from "./tabs";

export const metadata: Metadata = {
  title: "API Marketplace — 01scale",
  description:
    "What goes into an API marketplace: catalogue, packaging, commercial model, developer experience, partner onboarding, agent access, governance and the P&L. Then two marketplaces built on it.",
};

// Level 1 of the API Marketplace (01SCALE-V1-E0-58): the generic structure every API marketplace needs.
const layers = [
  {
    title: "Catalogue and discovery",
    text: "Capabilities turned into API products a partner can find by the job they need done.",
    items: ["A listing per product: the job, who it is for, status, version, SLA", "Search and browse by job, not by team", "A live playground on every listing"],
  },
  {
    title: "Packaging",
    text: "The step from what engineering built to what a partner buys.",
    items: ["Capability → API product → package → plan", "Packages by partner shape, not by org chart", "A defined customization surface per product"],
  },
  {
    title: "Commercial model",
    text: "How the marketplace makes money, per capability and per partner.",
    items: ["Platform fee, variable fee (per call or take rate) or hybrid", "Free tier and self-serve plans; enterprise contracts", "Custom deals framework; metering and billing"],
  },
  {
    title: "Developer experience",
    text: "Time to first call is the product's first impression.",
    items: ["OpenAPI contract, docs written as products, SDKs", "Sandbox with deterministic mock data and edge-case scenarios", "Self-serve keys, usage dashboard, changelog"],
  },
  {
    title: "Partner onboarding and lifecycle",
    text: "From sign-up to a phased production rollout.",
    items: ["Sandbox → certification suite → agreement → production keys", "Phased go-live with booking and error rates watched", "Expansion: more capabilities per partner"],
  },
  {
    title: "Agent access",
    text: "The next buyer is often an AI agent acting for a person or a developer.",
    items: ["An MCP server with the same operations as the API", "API keys and scopes for use without a browser", "Stable error codes and idempotent writes"],
  },
  {
    title: "Trust and governance",
    text: "What lets an enterprise sign.",
    items: ["Auth, scopes, rate limits and quotas per plan", "Versioning and a deprecation policy partners can plan around", "Status page, SLAs, audit log, data privacy"],
  },
  {
    title: "Metrics and P&L",
    text: "The marketplace is a business, measured like one.",
    items: ["GBV, take rate and revenue per capability", "Unit economics: contribution margin per capability", "Time to first call, activation, expansion, partner NPS"],
  },
];

const zeroToOne = [
  { phase: "Prototype", what: "Mock the APIs and the partner portal with AI tools before engineering commits: a playground and a pricing simulator test the packaging with real partners." },
  { phase: "Design partners", what: "Three partners of different shapes, one capability package each; the contract and the onboarding are written from what they hit." },
  { phase: "Productize", what: "Self-serve sign-up, sandbox and certification, so the next partner needs no engineer to start." },
  { phase: "Scale", what: "More capabilities, enterprise packaging, custom deals, and a P&L per capability reviewed with Finance." },
];

export default function ApiMarketplace() {
  return (
    <>
      <section className="hero hero-small">
        <div className="container">
          <p className="eyebrow">Platform as a business</p>
          <h1>API Marketplace</h1>
          <p className="lead">
            An API marketplace is how a platform&apos;s capabilities reach partners as products: found,
            packaged, priced, integrated and measured. This section shows what goes into one, then two
            marketplaces built on that structure.
          </p>
        </div>
      </section>

      <div className="container">
        <MarketplaceTabs current="/api-marketplace" />
      </div>

      <div className="container content">
        <section className="mp-tree" aria-label="The two marketplaces">
          <p className="mp-tree-root">API Marketplace: the structure below, applied twice</p>
          <div className="mp-tree-children">
            <Link className="mp-tree-child" href="/api-marketplace/platform">
              <strong>01scale Platform APIs →</strong>
              <p>
                My own platform&apos;s six services and gateway as API products: one contract each, an MCP
                server each, packaged for apps and agents.
              </p>
            </Link>
            <Link className="mp-tree-child" href="/api-marketplace/travel">
              <strong>Travel API Marketplace (example) →</strong>
              <p>
                A worked example for lodging and cars: eleven capabilities packaged and priced, a mock API
                playground, a commercial model simulator, onboarding, launch waves and the P&amp;L.
              </p>
            </Link>
          </div>
        </section>

        <h2>What goes into an API marketplace</h2>
        <p className="note">Eight layers. Engineering owns the systems underneath; the marketplace owns these.</p>
        <ol className="mp-layers">
          {layers.map((layer, i) => (
            <li className="mp-layer" key={layer.title}>
              <span className="mp-layer-number">LAYER {i + 1}</span>
              <h3>{layer.title}</h3>
              <p>{layer.text}</p>
              <ul>
                {layer.items.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </li>
          ))}
        </ol>

        <h2>How I build one from zero to one</h2>
        <p className="note">A prototype before a PRD: every phase starts with something a partner can try.</p>
        <div className="cards">
          {zeroToOne.map((step, i) => (
            <section className="card" key={step.phase}>
              <p className="eyebrow">
                {i + 1}. {step.phase}
              </p>
              <p>{step.what}</p>
            </section>
          ))}
        </div>
      </div>
    </>
  );
}
