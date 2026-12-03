import type { Metadata } from "next";
import MarketplaceTabs from "../tabs";
import {
  capabilities,
  commercialRules,
  launchWaves,
  onboardingSteps,
  ownership,
  packages,
  pnlMetrics,
} from "./data";
import Playground from "./playground";
import Simulator from "./simulator";

export const metadata: Metadata = {
  title: "Travel API Marketplace (example) — API Marketplace — 01scale",
  description:
    "A worked example of a lodging and cars API marketplace: capabilities packaged and priced, a mock API playground, a commercial model simulator, onboarding, launch waves and the P&L.",
};

const byslug = new Map(capabilities.map((c) => [c.slug, c]));

export default function TravelMarketplace() {
  return (
    <>
      <section className="hero hero-small">
        <div className="container">
          <p className="eyebrow">API Marketplace · Worked example</p>
          <h1>Travel API Marketplace</h1>
          <p className="lead">
            How I would turn a lodging and cars technology stack into a marketplace partners buy from: eleven
            capabilities owned by capability teams, packaged by partner shape, priced on platform, variable or
            hybrid fees, and tried in a playground before engineering commits.
          </p>
          <p className="hero-meta">
            <span>{capabilities.length} capabilities</span>
            <span>{packages.length} packages</span>
            <span>Mock playground + pricing simulator</span>
          </p>
        </div>
      </section>

      <div className="container">
        <MarketplaceTabs current="/api-marketplace/travel" />
      </div>

      <div className="container content">
        <p className="note">
          <strong>An illustration, not a real product.</strong> The capability list follows a public job
          description for a travel API marketplace. Every name, price, rate, hotel and response on this page is
          made up; no company&apos;s API or data is used.
        </p>

        <h2>1. Packages: what a partner buys</h2>
        <p className="note">
          Packaged by the partner&apos;s job, not by the team that built the system. One capability can sit in
          several packages.
        </p>
        <div className="mp-layers">
          {packages.map((p) => (
            <section className="mp-layer" key={p.slug}>
              <span className="mp-layer-number">{p.forWho.toUpperCase()}</span>
              <h3>{p.name}</h3>
              <p>“{p.job}”</p>
              <ul>
                <li>
                  <strong>Model:</strong> {p.model}
                </li>
                <li>
                  <strong>Onboarding:</strong> {p.onboarding}
                </li>
                <li>
                  <strong>Example:</strong> {p.example}
                </li>
              </ul>
              <div className="mp-chips">
                {p.capabilities.map((slug) => (
                  <span className="chip" key={slug}>
                    {byslug.get(slug)?.name}
                  </span>
                ))}
              </div>
            </section>
          ))}
        </div>

        <h2>2. The capability catalogue</h2>
        <p className="note">Each capability as an external API product: its job, fee, price and what a partner can configure.</p>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Capability</th>
                <th>What it does</th>
                <th>Fee model</th>
                <th>Price (illustrative)</th>
                <th>Partner can configure</th>
                <th>Endpoint</th>
              </tr>
            </thead>
            <tbody>
              {capabilities.map((c) => (
                <tr key={c.slug}>
                  <th>{c.name}</th>
                  <td>
                    {c.does}
                    <br />
                    <span className="muted small">Buyer: {c.buyer}</span>
                  </td>
                  <td>{c.fee}</td>
                  <td>{c.price}</td>
                  <td>{c.customize}</td>
                  <td>
                    <code>{c.endpoint}</code>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2>3. Try it: mock API playground</h2>
        <p className="note">
          Four endpoints running on mock data in your browser. Change the partner configuration and the response
          changes: the way I test packaging and customization with partners before a line of production code.
        </p>
        <Playground />

        <h2>4. Commercial model: platform, variable or hybrid</h2>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Model</th>
                <th>Use it when</th>
                <th>Why</th>
                <th>Risk</th>
              </tr>
            </thead>
            <tbody>
              {commercialRules.map((r) => (
                <tr key={r.choice}>
                  <th>{r.choice}</th>
                  <td>{r.when}</td>
                  <td>{r.why}</td>
                  <td>{r.risk}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">Model one partner: where does a platform fee plus a lower take rate beat a straight take rate?</p>
        <Simulator />

        <h2>5. Partner onboarding: time to first value</h2>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Step</th>
                <th>What happens</th>
                <th>Target</th>
              </tr>
            </thead>
            <tbody>
              {onboardingSteps.map((s, i) => (
                <tr key={s.step}>
                  <th>
                    {i + 1}. {s.step}
                  </th>
                  <td>{s.what}</td>
                  <td>{s.target}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2>6. Working with capability teams</h2>
        <p className="note">
          The marketplace does not own the engineering underneath. It owns the contract, the package, the price
          and the partner experience, and agrees the rest with each capability PM.
        </p>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Area</th>
                <th>Marketplace PM</th>
                <th>Capability PM</th>
              </tr>
            </thead>
            <tbody>
              {ownership.map((o) => (
                <tr key={o.area}>
                  <th>{o.area}</th>
                  <td>{o.marketplace}</td>
                  <td>{o.capability}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <h2>7. Go to market: three launch waves</h2>
        <div className="cards">
          {launchWaves.map((w) => (
            <section className="card" key={w.wave}>
              <p className="eyebrow">{w.wave}</p>
              <p>
                <strong>Capabilities:</strong> {w.capabilities}
              </p>
              <p>
                <strong>Partners:</strong> {w.partners}
              </p>
              <p>
                <strong>Success:</strong> {w.success}
              </p>
            </section>
          ))}
        </div>

        <h2>8. The P&amp;L: what I would track with Finance</h2>
        <div className="mp-scroll">
          <table className="cost-table mp-table">
            <thead>
              <tr>
                <th>Metric</th>
                <th>Why it matters</th>
              </tr>
            </thead>
            <tbody>
              {pnlMetrics.map((m) => (
                <tr key={m.metric}>
                  <th>{m.metric}</th>
                  <td>{m.why}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}
