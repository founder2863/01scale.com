"use client";

import { useState } from "react";

// Commercial model simulator for the travel example (01SCALE-V1-E0-58): variable fee versus
// platform fee plus a lower take rate, for one partner. Made-up numbers, run in the browser.

const usd = (n: number) =>
  n >= 1_000_000 ? `$${(n / 1_000_000).toFixed(2)}M` : `$${Math.round(n).toLocaleString("en-US")}`;

export default function Simulator() {
  const [bookings, setBookings] = useState(20_000); // a month
  const [abv, setAbv] = useState(450); // average booking value, $
  const [searchesPerBooking, setSearches] = useState(40);
  const [takeRate, setTakeRate] = useState(3.0); // % of GBV, variable model
  const [platformFee, setPlatformFee] = useState(150_000); // $ a month, hybrid model
  const [hybridRate, setHybridRate] = useState(1.8); // % of GBV, hybrid model

  const gbv = bookings * abv;
  const calls = bookings * searchesPerBooking * 3; // autocomplete, polygons and tax calls per search
  const perCall = (calls / 1000) * 0.3; // blended $0.30 per 1,000 calls
  const variable = gbv * (takeRate / 100) + perCall;
  const hybrid = platformFee + gbv * (hybridRate / 100) + perCall;
  const gap = (takeRate - hybridRate) / 100;
  const crossover = gap > 0 ? platformFee / gap : Infinity;
  const better = hybrid < variable ? "hybrid" : "variable";

  // How the variable model's revenue splits across capabilities (illustrative shares of the take rate).
  const split = [
    { name: "Connect", share: 0.62 },
    { name: "Ranking", share: 0.1 },
    { name: "Pricing", share: 0.07 },
    { name: "Dedup / Auction", share: 0.11 },
    { name: "Mapping", share: 0.1 },
  ].map((s) => ({ ...s, value: gbv * (takeRate / 100) * s.share }));
  split.push({ name: "Per-call APIs", share: 0, value: perCall });
  const maxSplit = Math.max(...split.map((s) => s.value));

  return (
    <div className="simulator">
      <div className="simulator-inputs">
        <Field label="Bookings a month" value={bookings} set={setBookings} min={1000} max={200000} step={1000} />
        <Field label="Average booking value ($)" value={abv} set={setAbv} min={100} max={1500} step={10} />
        <Field label="Searches per booking" value={searchesPerBooking} set={setSearches} min={5} max={120} step={1} />
        <Field label="Variable model: take rate (%)" value={takeRate} set={setTakeRate} min={0.5} max={6} step={0.1} />
        <Field label="Hybrid: platform fee ($ a month)" value={platformFee} set={setPlatformFee} min={0} max={500000} step={5000} />
        <Field label="Hybrid: take rate (%)" value={hybridRate} set={setHybridRate} min={0} max={6} step={0.1} />
      </div>

      <div className="stat-row">
        <div className="stat">
          <span className="stat-value">{usd(gbv)}</span>
          <span className="stat-label">GBV a month</span>
        </div>
        <div className={`stat ${better === "variable" ? "stat-pick" : ""}`}>
          <span className="stat-value">{usd(variable)}</span>
          <span className="stat-label">Partner pays, variable ({((variable / gbv) * 100).toFixed(2)}% effective)</span>
        </div>
        <div className={`stat ${better === "hybrid" ? "stat-pick" : ""}`}>
          <span className="stat-value">{usd(hybrid)}</span>
          <span className="stat-label">Partner pays, hybrid ({((hybrid / gbv) * 100).toFixed(2)}% effective)</span>
        </div>
        <div className="stat">
          <span className="stat-value">{Number.isFinite(crossover) ? usd(crossover) : "Never"}</span>
          <span className="stat-label">Crossover GBV a month: above it, hybrid is cheaper for the partner</span>
        </div>
      </div>
      <p className="muted small">
        At this volume the partner is better off on the <strong>{better}</strong> model, and the marketplace
        gives up {usd(Math.abs(variable - hybrid))} a month by offering it. The negotiation is where to put
        the crossover: low enough to win the partner, high enough to keep the margin.
      </p>

      <p className="eyebrow">Variable model revenue by capability</p>
      <ul className="bars">
        {split.map((s) => (
          <li key={s.name}>
            <span className="bars-label">{s.name}</span>
            <span className="bars-track">
              <span className="bars-fill" style={{ width: `${(s.value / maxSplit) * 100}%` }} />
            </span>
            <span className="bars-value">{usd(s.value)}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function Field({
  label,
  value,
  set,
  min,
  max,
  step,
}: {
  label: string;
  value: number;
  set: (n: number) => void;
  min: number;
  max: number;
  step: number;
}) {
  return (
    <label>
      {label}: <strong>{value.toLocaleString("en-US")}</strong>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(e) => set(Number(e.target.value))} />
    </label>
  );
}
