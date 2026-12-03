"use client";

import { useMemo, useState } from "react";

// A mock API playground for the travel example (01SCALE-V1-E0-58). Everything runs in the browser
// on made-up data: no network call, no real supplier, hotel or partner.

type Hotel = { id: string; name: string; area: string; price: number; quality: number; margin: number; km: number };

const HOTELS: Hotel[] = [
  { id: "htl_101", name: "Harbour Light Hotel", area: "Old Town", price: 182, quality: 4.6, margin: 0.11, km: 0.4 },
  { id: "htl_102", name: "Casa Azulejo", area: "Old Town", price: 139, quality: 4.4, margin: 0.16, km: 0.9 },
  { id: "htl_103", name: "Riverside Suites", area: "Riverfront", price: 221, quality: 4.8, margin: 0.09, km: 1.6 },
  { id: "htl_104", name: "The Tram Stop Inn", area: "Hilltop", price: 96, quality: 3.9, margin: 0.14, km: 2.2 },
  { id: "htl_105", name: "Atlantic View Resort", area: "Beachfront", price: 264, quality: 4.5, margin: 0.18, km: 6.5 },
  { id: "htl_106", name: "Station Square Hotel", area: "Central", price: 118, quality: 4.1, margin: 0.12, km: 1.1 },
];

const PLACES = [
  { id: "poly_old_town", type: "neighbourhood", name: "Old Town" },
  { id: "poly_riverfront", type: "neighbourhood", name: "Riverfront" },
  { id: "apt_main", type: "airport", name: "Main Airport (zone)" },
  { id: "poly_beach", type: "area", name: "Beachfront (near the beach)" },
  { id: "htl_101", type: "hotel", name: "Harbour Light Hotel" },
  { id: "htl_103", type: "hotel", name: "Riverside Suites" },
  { id: "lmk_castle", type: "landmark", name: "Hilltop Castle" },
];

const OFFERS = [
  { supplier: "Supplier A", room: "Deluxe King", net: 150, sell: 172, reliability: 0.99 },
  { supplier: "Supplier B", room: "King Room, City View", net: 141, sell: 168, reliability: 0.95 },
  { supplier: "Supplier C", room: "Deluxe Double, King Bed", net: 146, sell: 175, reliability: 0.98 },
];

const MARKETS = {
  US: { label: "United States (city tax + resort fee)", taxRate: 0.155, fee: 25, allIn: false },
  EU: { label: "Portugal (VAT included, city tax at the hotel)", taxRate: 0.06, fee: 0, allIn: true },
  CA: { label: "Canada (GST + provincial + destination fee)", taxRate: 0.16, fee: 8, allIn: true },
} as const;

type Op = "autocomplete" | "rank" | "dedupe" | "price";

const OPS: { id: Op; label: string; method: string; path: string }[] = [
  { id: "autocomplete", label: "Autocomplete", method: "GET", path: "/geo/v1/autocomplete" },
  { id: "rank", label: "Ranking", method: "POST", path: "/lodging/v1/rank" },
  { id: "dedupe", label: "Deduplication / Auction", method: "POST", path: "/lodging/v1/offers:dedupe" },
  { id: "price", label: "Pricing + Taxes", method: "POST", path: "/lodging/v1/price" },
];

const round = (n: number) => Math.round(n * 100) / 100;

export default function Playground() {
  const [op, setOp] = useState<Op>("rank");
  const [query, setQuery] = useState("ri");
  const [wPrice, setWPrice] = useState(50);
  const [wQuality, setWQuality] = useState(35);
  const [wMargin, setWMargin] = useState(15);
  const [rule, setRule] = useState<"lowest" | "margin" | "margin_within_2pct">("margin_within_2pct");
  const [base, setBase] = useState(180);
  const [markup, setMarkup] = useState(8);
  const [member, setMember] = useState(10);
  const [market, setMarket] = useState<keyof typeof MARKETS>("US");

  const current = OPS.find((o) => o.id === op)!;

  const { request, response } = useMemo(() => {
    if (op === "autocomplete") {
      const q = query.trim().toLowerCase();
      const hits = q ? PLACES.filter((p) => p.name.toLowerCase().includes(q)) : [];
      return {
        request: { query: { q: query, locale: "en", limit: 5 } },
        response: { data: hits.slice(0, 5), meta: { latencyMs: 18 + hits.length * 2 } },
      };
    }
    if (op === "rank") {
      const total = wPrice + wQuality + wMargin || 1;
      const maxP = Math.max(...HOTELS.map((h) => h.price));
      const minP = Math.min(...HOTELS.map((h) => h.price));
      const ranked = HOTELS.map((h) => {
        const priceScore = 1 - (h.price - minP) / (maxP - minP);
        const qualityScore = (h.quality - 3.5) / 1.5;
        const marginScore = h.margin / 0.2;
        const score = (wPrice * priceScore + wQuality * qualityScore + wMargin * marginScore) / total;
        return { id: h.id, name: h.name, price: h.price, rating: h.quality, score: round(score) };
      }).sort((a, b) => b.score - a.score);
      return {
        request: {
          body: {
            polygonId: "poly_city_centre",
            checkIn: "2027-03-12",
            nights: 2,
            weights: { price: wPrice / total, quality: wQuality / total, partnerMargin: wMargin / total },
          },
        },
        response: { data: ranked.map((r, i) => ({ position: i + 1, ...r })), meta: { model: "rank-v3 (mock)" } },
      };
    }
    if (op === "dedupe") {
      const lowest = Math.min(...OFFERS.map((o) => o.sell));
      const withMargin = OFFERS.map((o) => ({ ...o, margin: o.sell - o.net }));
      let pool = withMargin;
      if (rule === "margin_within_2pct") pool = withMargin.filter((o) => o.sell <= lowest * 1.02);
      const winner =
        rule === "lowest"
          ? [...pool].sort((a, b) => a.sell - b.sell || b.reliability - a.reliability)[0]
          : [...pool].sort((a, b) => b.margin * b.reliability - a.margin * a.reliability)[0];
      return {
        request: {
          body: { propertyId: "htl_102", rule, offers: OFFERS.map(({ supplier, room, net, sell }) => ({ supplier, room, net, sell })) },
        },
        response: {
          data: {
            mappedRoom: "Deluxe King (room mapping: 3 supplier rooms matched)",
            winner: { supplier: winner.supplier, sell: winner.sell, margin: winner.margin },
            suppressed: OFFERS.filter((o) => o.supplier !== winner.supplier).map((o) => o.supplier),
            reason:
              rule === "lowest"
                ? "Lowest sell price"
                : rule === "margin"
                  ? "Best margin × reliability"
                  : "Best margin × reliability among offers within 2% of the lowest price",
          },
        },
      };
    }
    const m = MARKETS[market];
    const marked = base * (1 + markup / 100);
    const discount = marked * (member / 100);
    const room = marked - discount;
    const taxes = room * m.taxRate;
    const total = room + taxes + m.fee;
    return {
      request: { body: { supplierRate: base, currency: "USD", market, rules: { markupPct: markup, memberDiscountPct: member } } },
      response: {
        data: {
          roomRate: round(room),
          taxes: round(taxes),
          mandatoryFees: m.fee,
          total: round(total),
          displayPrice: m.allIn ? round(total) : round(room),
          display: m.allIn ? "All-in price required in this market" : "Room rate shown; taxes and fees before checkout",
          partnerMargin: round(room - base),
        },
      },
    };
  }, [op, query, wPrice, wQuality, wMargin, rule, base, markup, member, market]);

  return (
    <div className="playground">
      <div className="playground-ops" role="tablist" aria-label="Mock endpoints">
        {OPS.map((o) => (
          <button
            key={o.id}
            type="button"
            role="tab"
            aria-selected={op === o.id}
            className={op === o.id ? "is-active" : ""}
            onClick={() => setOp(o.id)}
          >
            {o.label}
          </button>
        ))}
      </div>

      <div className="playground-body">
        <div className="playground-config">
          <p className="eyebrow">Partner configuration</p>
          {op === "autocomplete" && (
            <label>
              Type a place
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="ri, old, air…" />
            </label>
          )}
          {op === "rank" && (
            <>
              <Slider label="Weight on price" value={wPrice} set={setWPrice} />
              <Slider label="Weight on quality" value={wQuality} set={setWQuality} />
              <Slider label="Weight on partner margin" value={wMargin} set={setWMargin} />
              <p className="muted small">Move margin up and watch the order change: the trade-off a partner controls.</p>
            </>
          )}
          {op === "dedupe" && (
            <label>
              Auction rule
              <select value={rule} onChange={(e) => setRule(e.target.value as typeof rule)}>
                <option value="lowest">Lowest price wins</option>
                <option value="margin">Best margin wins</option>
                <option value="margin_within_2pct">Best margin within 2% of lowest</option>
              </select>
            </label>
          )}
          {op === "price" && (
            <>
              <Slider label="Supplier rate ($)" value={base} set={setBase} min={60} max={400} />
              <Slider label="Markup (%)" value={markup} set={setMarkup} max={25} />
              <Slider label="Member discount (%)" value={member} set={setMember} max={20} />
              <label>
                Market
                <select value={market} onChange={(e) => setMarket(e.target.value as keyof typeof MARKETS)}>
                  {Object.entries(MARKETS).map(([k, v]) => (
                    <option key={k} value={k}>
                      {v.label}
                    </option>
                  ))}
                </select>
              </label>
            </>
          )}
        </div>

        <div className="playground-io">
          <p className="endpoint-line">
            <span className={`method method-${current.method.toLowerCase()}`}>{current.method}</span>
            <code>{current.path}</code>
            <span className="status">Mock</span>
          </p>
          <p className="eyebrow">Request</p>
          <pre className="code">{JSON.stringify(request, null, 2)}</pre>
          <p className="eyebrow">Response · 200</p>
          <pre className="code">{JSON.stringify(response, null, 2)}</pre>
        </div>
      </div>
    </div>
  );
}

function Slider({
  label,
  value,
  set,
  min = 0,
  max = 100,
}: {
  label: string;
  value: number;
  set: (n: number) => void;
  min?: number;
  max?: number;
}) {
  return (
    <label>
      {label}: <strong>{value}</strong>
      <input type="range" min={min} max={max} value={value} onChange={(e) => set(Number(e.target.value))} />
    </label>
  );
}
