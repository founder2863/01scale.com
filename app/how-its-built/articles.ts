import { readFileSync } from "node:fs";
import path from "node:path";
import { marked } from "marked";

// Nikhil's published articles, shown verbatim from one Markdown file each in content/articles/: the
// Expensive Mistakes tab's (01SCALE-V1-E0-47), one heading per domain, and the Agents tab's article
// (01SCALE-V1-E19-12). The text is his; never edit it here.

export type Article = {
  slug: string;
  title: string;
  // The How It's Built tab the article belongs to; its page is /how-its-built/<tab>/<slug>.
  tab: "expensive-mistakes" | "agents";
  domain: string;
  // Where it first appeared. Null when it is first published here.
  source: string | null;
  published: string;
  // The original post. Null when there is no address yet; the page then shows no link.
  originalUrl: string | null;
  file: string;
  // Each item of the article's "Sources" list, as written, to the original it names (01SCALE-V1-E19-12
  // AC1). The text is never changed: each item becomes a link, or, when it names several, gets one per
  // original after it.
  sourceLinks?: Record<string, string[]>;
};

export const articles: Article[] = [
  {
    slug: "beyond-the-happy-path",
    title: "Beyond the Happy Path: 10 Lessons from Building Embedded Payments in Vertical SaaS",
    domain: "Payments",
    source: "LinkedIn",
    published: "3 Nov 2026",
    originalUrl: "https://www.linkedin.com/pulse/beyond-happy-path-10-lessons-from-building-embedded-saas-shrivastava-3f79c/",
    file: "content/articles/beyond-the-happy-path.md",
    tab: "expensive-mistakes",
  },
  {
    slug: "agents-dont-have-one-level",
    title: "Agents Don't Have One Level: Capability, Autonomy and Risk",
    tab: "agents",
    domain: "Article",
    source: null,
    published: "8 Dec 2026",
    originalUrl: null,
    file: "content/articles/agents-dont-have-one-level.md",
    // From the source list in 01SCALE-V1-E19-12 (docs/01scale/v1/EPICS.md); Nikhil confirms each link.
    sourceLinks: {
      "Levels of Autonomy for AI Agents, Feng, McDonald and Zhang, University of Washington": ["https://arxiv.org/abs/2506.12469"],
      "Separating Capability from Permission, ExxonMobil": ["https://arxiv.org/abs/2607.23438"],
      "Agentic AI Autonomy Levels and Control Framework and post-incident assessment, Cloud Security Alliance": [
        "https://labs.cloudsecurityalliance.org/research/agentic-ai-autonomy-levels-control-framework-v2-csa-styled/",
        "https://labs.cloudsecurityalliance.org/research/autonomy-levels-framework-update-assessment-v1-csa-styled/",
      ],
      "Uniform governance will lead to agent failure, Gartner": [
        "https://www.gartner.com/en/newsroom/press-releases/2026-05-26-gartner-says-applying-uniform-governance-across-ai-agents-will-lead-to-enterprise-ai-agent-failure",
      ],
      "Closing the agent trust gap with graduated autonomy, Amazon Web Services": [
        "https://aws.amazon.com/blogs/architecture/closing-the-ai-agent-trust-gap-with-graduated-autonomy/",
      ],
      "Measuring AI agent autonomy in practice and Building multi-agent systems, Anthropic": [
        "https://www.anthropic.com/research/measuring-agent-autonomy",
        "https://claude.com/blog/building-multi-agent-systems-when-and-how-to-use-them",
      ],
      "Copilot cloud agent risks and mitigations, GitHub": ["https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations"],
      "Phishing Triage Agent, Microsoft": [
        "https://learn.microsoft.com/en-us/defender-xdr/phishing-triage-agent",
        "https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/announcing-public-preview-phishing-triage-agent-in-microsoft-defender/4438301",
      ],
      "Policy Agent overview and 10,000 expense policies, Ramp": [
        "https://support.ramp.com/policy-agent-overview",
        "https://ramp.com/blog/its-time-to-rewrite-your-expense-policy-for-ai-insights-from-10000-expense-policies",
      ],
      "Fin resolution rates, Intercom via WorkOS": ["https://www.intercom.com/blog/from-resolutions-to-outcomes-evolving-how-fin-delivers-value"],
      "Agentforce on Salesforce Help, Salesforce": ["https://www.salesforce.com/blog/support-requests-agentforce/"],
      "CodeMender and AlphaEvolve, Google DeepMind": [
        "https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security/",
        "https://deepmind.google/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/",
      ],
      "Amazon Q Developer Java upgrades, Amazon Web Services": [
        "https://aws.amazon.com/blogs/devops/amazon-q-developer-just-reached-a-260-million-dollar-milestone/",
      ],
      "Agent cards and approval, CoinGecko, on Visa and Mastercard agent payments": ["https://www.coingecko.com/learn/top-agent-cards-ai-payments"],
      "Replit deletes production database, The Register": ["https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/"],
    },
  },
];

// Expensive Mistakes' domains in the order they appear on the tab, each with its articles.
const mistakeArticles = articles.filter((item) => item.tab === "expensive-mistakes");
export const articleDomains = [...new Set(mistakeArticles.map((item) => item.domain))].map((domain) => ({
  domain,
  items: mistakeArticles.filter((item) => item.domain === domain),
}));

// An article is found only under its own tab, so each has exactly one address.
export const findArticle = (slug: string, tab: Article["tab"] = "expensive-mistakes") =>
  articles.find((item) => item.slug === slug && item.tab === tab);

export const articleHref = (article: Article) => `/how-its-built/${article.tab}/${article.slug}`;

const escapeAttr = (text: string) => text.replace(/&/g, "&amp;").replace(/"/g, "&quot;");

// Turns each item of the Sources list into links to the originals, without changing its words. An item
// that matches no entry stays plain text, and the build fails, so a source never goes unlinked.
function linkSources(html: string, article: Article): string {
  const links = article.sourceLinks;
  if (!links) return html;
  const seen = new Set<string>();
  const out = html.replace(/<li>([^<]*)<\/li>/g, (whole, text: string) => {
    const key = text.replace(/&amp;/g, "&").replace(/&#39;/g, "'").trim();
    const urls = links[key];
    if (!urls) return whole;
    seen.add(key);
    if (urls.length === 1) return `<li><a href="${escapeAttr(urls[0])}">${text}</a></li>`;
    const each = urls.map((url, i) => `<a href="${escapeAttr(url)}">original ${i + 1}</a>`).join(", ");
    return `<li>${text} (${each})</li>`;
  });
  const missing = Object.keys(links).filter((key) => !seen.has(key));
  if (missing.length) throw new Error(`articles: no Sources item matches ${missing.join("; ")} in ${article.file}`);
  return out;
}

// The article as HTML, read and rendered at build time, split at each "##" heading so every section
// can be collapsed. The text before the first heading is the introduction and always shows. Null while
// the file is empty, so the page shows "Coming Soon..." instead of inventing text. The file is in the
// repository, so it is trusted.
export type ArticleBody = { intro: string; sections: { heading: string; html: string }[] };

export function articleBody(article: Article): ArticleBody | null {
  const markdown = readFileSync(path.join(process.cwd(), article.file), "utf8");
  if (!markdown.trim()) return null;
  const render = (text: string) => marked.parse(text, { async: false }) as string;
  // An HTML comment at the top of the file is the editor's note, not the article: it is never shown.
  const text = markdown.replace(/^\s*<!--[\s\S]*?-->\s*/, "");
  // A sentence Nikhil marked to reword blocks publishing until he rewords it (01SCALE-V1-E19-12 AC1).
  if (text.includes("TO REWORD")) throw new Error(`articles: ${article.file} still has a "TO REWORD" note`);
  const [intro, ...rest] = text.split(/^## /m);
  return {
    intro: render(intro),
    sections: rest.map((chunk) => {
      const newline = chunk.indexOf("\n");
      const title = newline === -1 ? chunk : chunk.slice(0, newline);
      const body = newline === -1 ? "" : chunk.slice(newline + 1);
      const html = title.trim() === "Sources" ? linkSources(render(body), article) : render(body);
      return { heading: marked.parseInline(title.trim(), { async: false }) as string, html };
    }),
  };
}
