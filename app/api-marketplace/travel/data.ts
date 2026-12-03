// The worked example: a travel-commerce API marketplace (01SCALE-V1-E0-58).
// An illustration, not a real product: the capability list follows a public job description for a
// lodging and cars API marketplace; every name, price, rate and response here is made up for this page.

export type FeeModel = "Per call" | "Take rate on GBV" | "Platform fee" | "Per property / month" | "Custom";

export type Capability = {
  slug: string;
  name: string;
  does: string;
  buyer: string;
  owner: string; // the capability team that owns the system underneath
  fee: FeeModel;
  price: string;
  customize: string; // what a partner can configure
  endpoint: string;
};

export type Package = {
  slug: string;
  name: string;
  forWho: string;
  job: string;
  capabilities: string[];
  model: string;
  example: string;
  onboarding: string;
};

export const capabilities: Capability[] = [
  {
    slug: "connect",
    name: "Connect",
    does: "One connection to many lodging and car suppliers: availability, rates and booking, normalized into one contract.",
    buyer: "Travel portals and banks that do not want to integrate suppliers one by one",
    owner: "Connectivity orchestration team",
    fee: "Take rate on GBV",
    price: "1.5% to 4% of booked value, by supplier mix",
    customize: "Which suppliers, markets and rate types (public, member, package) are switched on",
    endpoint: "POST /lodging/v1/availability",
  },
  {
    slug: "search-polygons",
    name: "Search Polygons",
    does: "Search by an area people think in (a neighbourhood, an airport zone, \"near the beach\") rather than a city code.",
    buyer: "Portals with map search and points-of-interest pages",
    owner: "Search team",
    fee: "Per call",
    price: "$0.40 per 1,000 calls",
    customize: "Custom polygons for a partner's own destinations and campaigns",
    endpoint: "GET /geo/v1/polygons?q=",
  },
  {
    slug: "autocomplete",
    name: "Autocomplete",
    does: "Type-ahead for destinations, hotels, airports and landmarks, in many languages.",
    buyer: "Any partner with a search box: the lowest-friction first integration",
    owner: "Search team",
    fee: "Per call",
    price: "$0.10 per 1,000 calls; free up to 1M a month",
    customize: "Boost the partner's own destinations; hide places it does not sell",
    endpoint: "GET /geo/v1/autocomplete?q=",
  },
  {
    slug: "ranking",
    name: "Ranking",
    does: "Sorts results for conversion: price, quality, distance and the partner's own margin goals, learned from booking data.",
    buyer: "Portals that sell inventory and want better conversion per search",
    owner: "Pricing and sort team (data science)",
    fee: "Take rate on GBV",
    price: "Included with Connect; 0.3% of GBV when used on a partner's own inventory",
    customize: "Weights for price, quality and margin; pinned or excluded properties",
    endpoint: "POST /lodging/v1/rank",
  },
  {
    slug: "content-mapping",
    name: "Content & Property Mapping",
    does: "Matches the same hotel across suppliers into one property record with the best photos, descriptions and amenities.",
    buyer: "Anyone aggregating more than one supplier, including OTAs with their own connections",
    owner: "Content mapping team",
    fee: "Per property / month",
    price: "$0.02 per mapped property a month",
    customize: "Source priority per field (photos from one supplier, descriptions from another)",
    endpoint: "POST /content/v1/properties:match",
  },
  {
    slug: "room-mapping",
    name: "Room Mapping",
    does: "Matches room types across suppliers (\"Deluxe King\" and \"King Room, City View\") so prices compare like for like.",
    buyer: "Portals showing several suppliers' rates for one hotel",
    owner: "Content mapping team",
    fee: "Per call",
    price: "$1.00 per 1,000 room matches",
    customize: "Strictness: exact match only, or close matches flagged",
    endpoint: "POST /content/v1/rooms:match",
  },
  {
    slug: "dedup-auction",
    name: "Deduplication / Auction",
    does: "When several suppliers sell the same room, shows one offer and picks the winner by price, margin and reliability.",
    buyer: "Multi-supplier portals that want one clean result per room",
    owner: "Connectivity orchestration team",
    fee: "Take rate on GBV",
    price: "Included with Connect",
    customize: "Auction rule: lowest price, best margin, or best margin within 2% of lowest price",
    endpoint: "POST /lodging/v1/offers:dedupe",
  },
  {
    slug: "pricing",
    name: "Pricing",
    does: "Markups, member discounts and price rules applied consistently across every supplier and channel.",
    buyer: "Banks and loyalty programmes with member pricing",
    owner: "Pricing and sort team",
    fee: "Take rate on GBV",
    price: "0.2% of GBV priced through it",
    customize: "Markup by market, star rating and channel; member tiers; price floors",
    endpoint: "POST /lodging/v1/price",
  },
  {
    slug: "taxes",
    name: "Taxes",
    does: "Taxes and fees per jurisdiction, shown the way local law requires (all-in pricing where it applies).",
    buyer: "Every partner that sells to travellers in more than one country",
    owner: "Taxes team",
    fee: "Per call",
    price: "$0.50 per 1,000 calculations",
    customize: "Display rules per market; partner's own merchant-of-record setup",
    endpoint: "POST /tax/v1/quote",
  },
  {
    slug: "extranet",
    name: "Extranet",
    does: "A portal and API for hotels and car agencies to load rates, availability and promotions directly.",
    buyer: "Independent hotels and regional car agencies (the supply side)",
    owner: "Extranet team",
    fee: "Platform fee",
    price: "Free for suppliers; commission on bookings it produces",
    customize: "Which partners a supplier's direct rates are sold through",
    endpoint: "PUT /extranet/v1/rates",
  },
  {
    slug: "custom-deals",
    name: "Custom Deals Engine",
    does: "Deals for one partner's customer segment: card-holder rates, status-tier perks, bundled credits.",
    buyer: "Large partners with distinct customer segments (premium card holders, frequent flyers)",
    owner: "Deals team",
    fee: "Custom",
    price: "Set per agreement: platform fee plus a lower take rate",
    customize: "Segment rules, funding source (supplier, partner or marketplace) and caps",
    endpoint: "POST /deals/v1/campaigns",
  },
];

export const packages: Package[] = [
  {
    slug: "discover",
    name: "Discover",
    forWho: "Any partner with a search box",
    job: "Make search feel smart in a week, with no supply integration.",
    capabilities: ["autocomplete", "search-polygons"],
    model: "Self-serve, per call, free tier",
    example: "A travel blog adds destination type-ahead in two days.",
    onboarding: "Self-serve: sign up, sandbox key, production key after a usage check",
  },
  {
    slug: "distribute",
    name: "Distribute",
    forWho: "Portals, banks and airlines that want to sell lodging and cars",
    job: "Sell hotels and cars on my own site with the best price for each room.",
    capabilities: ["connect", "content-mapping", "room-mapping", "dedup-auction", "ranking", "pricing", "taxes"],
    model: "Take rate on GBV, no platform fee",
    example: "A mid-size airline adds hotels to its booking flow.",
    onboarding: "Sales-assisted: sandbox, certification suite, then a phased rollout",
  },
  {
    slug: "enterprise",
    name: "Enterprise Portal",
    forWho: "The largest partners with their own customer segments",
    job: "Run a branded travel portal for my members, with deals only they get.",
    capabilities: ["connect", "content-mapping", "room-mapping", "dedup-auction", "ranking", "pricing", "taxes", "custom-deals"],
    model: "Platform fee plus a lower take rate; custom deals framework",
    example: "A card issuer launches a portal for premium card holders.",
    onboarding: "Dedicated team: design partner programme, multi-phase rollout",
  },
  {
    slug: "content",
    name: "Content as a service",
    forWho: "OTAs and wholesalers with their own supplier connections",
    job: "Clean up my own multi-supplier catalogue.",
    capabilities: ["content-mapping", "room-mapping"],
    model: "Per mapped property a month, plus per call",
    example: "A wholesaler maps 400,000 properties across five suppliers.",
    onboarding: "Self-serve trial on a sample of the partner's catalogue, then a contract",
  },
  {
    slug: "supply",
    name: "Supply",
    forWho: "Hotels and car agencies",
    job: "Reach the marketplace's partners without a channel manager.",
    capabilities: ["extranet"],
    model: "Free to suppliers; commission on bookings",
    example: "An independent hotel loads its rates and is sold on three portals.",
    onboarding: "Self-serve extranet, content check, then live",
  },
];

// Platform fee or variable fee: the decision rules the commercial model is built on.
export const commercialRules = [
  {
    choice: "Variable fee (take rate on GBV)",
    when: "The capability sits in the booking path and its value grows with what the partner sells.",
    why: "Aligns the marketplace with the partner: no booking, no fee. Lowers the barrier to start.",
    risk: "Revenue swings with travel demand; large partners push the rate down.",
  },
  {
    choice: "Variable fee (per call)",
    when: "The capability is used before a booking, at high volume, and its cost is per request (Autocomplete, Taxes).",
    why: "Matches price to cost to serve; easy to self-serve and to meter.",
    risk: "Partners cache to save calls; price per call has to stay far above cost per call.",
  },
  {
    choice: "Platform fee (fixed)",
    when: "A partner needs dedicated work: a branded portal, custom deals, an SLA, a named team.",
    why: "Covers fixed cost of serving the partner; gives Finance predictable revenue.",
    risk: "A barrier for partners who are not sure of volume; needs a clear value case.",
  },
  {
    choice: "Hybrid (platform fee plus lower take rate)",
    when: "Large partners with high, predictable GBV.",
    why: "The partner trades a fixed fee for a lower rate; the crossover point is the negotiation.",
    risk: "Mispriced crossover gives away margin; model it per partner before signing.",
  },
];

// Who owns what: the marketplace PM packages and sells; capability PMs own the systems.
export const ownership = [
  { area: "The underlying system, its roadmap and its quality", marketplace: "Consulted", capability: "Owns" },
  { area: "The external API contract (names, versions, deprecation)", marketplace: "Owns", capability: "Consulted" },
  { area: "Packaging, plans and price", marketplace: "Owns", capability: "Consulted on cost to serve" },
  { area: "Customization surface a partner may configure", marketplace: "Proposes", capability: "Approves" },
  { area: "Docs, sandbox, keys, onboarding and certification", marketplace: "Owns", capability: "Supplies test cases" },
  { area: "Per-capability revenue and unit economics", marketplace: "Owns, with Finance", capability: "Owns cost to serve" },
  { area: "Partner pipeline and launch sequence", marketplace: "Owns, with Commercial", capability: "Informed" },
];

export const onboardingSteps = [
  { step: "Discover", what: "Catalogue page per capability, with the job it does, price and a live playground.", target: "Under 5 minutes to understand fit" },
  { step: "Sandbox key", what: "Self-serve sign-up; a sandbox key with deterministic mock data.", target: "First call in under 15 minutes" },
  { step: "Build", what: "OpenAPI contract, SDKs, recorded scenarios (sold out, price change, supplier timeout), and MCP tools for coding agents.", target: "Integration in days, not months" },
  { step: "Certify", what: "An automated certification suite the partner runs against the sandbox: booking, cancel, price change, tax display.", target: "Pass rate visible to both sides" },
  { step: "Agree", what: "Plan or contract: self-serve plans accept terms online; enterprise deals use the custom deals framework.", target: "Self-serve: same day" },
  { step: "Go live", what: "Production keys, a phased rollout (1%, 10%, 50%, 100% of traffic) with booking and error rates watched at each step.", target: "Time to first booking tracked per partner" },
];

export const launchWaves = [
  {
    wave: "Wave 1: prove the pipe",
    capabilities: "Autocomplete, Search Polygons, Content & Property Mapping",
    partners: "Existing portal partners and a few self-serve developers",
    success: "20 active partners, first call under 15 minutes, no support ticket to get started",
  },
  {
    wave: "Wave 2: the booking path",
    capabilities: "Connect, Room Mapping, Deduplication / Auction, Ranking, Pricing, Taxes",
    partners: "Three design partners of different shapes: an airline, a bank, a regional OTA",
    success: "First bookings in 60 days; take rate holds; conversion at or above the partner's old stack",
  },
  {
    wave: "Wave 3: enterprise and supply",
    capabilities: "Custom Deals Engine, Extranet",
    partners: "One large partner with customer segments; independent hotels in two markets",
    success: "Hybrid contract signed at a modelled crossover; direct supply adds inventory not sold elsewhere",
  },
];

export const pnlMetrics = [
  { metric: "GBV through the marketplace", why: "The base most of the revenue is a share of." },
  { metric: "Effective take rate", why: "Marketplace revenue ÷ GBV, overall and per capability: shows whether discounts are eating the model." },
  { metric: "Revenue per capability", why: "Which capabilities earn, and which are loss leaders that pull the booking path." },
  { metric: "Contribution margin per capability", why: "Revenue minus supplier cost, compute and support: the unit economics." },
  { metric: "Time to first call, time to first booking", why: "The developer experience, measured; the leading indicator for revenue." },
  { metric: "Partner activation and expansion", why: "Share of signed partners live, and capabilities per partner over time." },
];
