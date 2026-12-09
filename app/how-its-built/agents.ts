// The agents kept in this repository under .claude/agents. Each entry mirrors
// that agent's file; when an agent changes, change its entry here.
const REPO = "https://github.com/founder2863/01scale.com/blob/main";

export const agents = [
  {
    name: "Epic reviewer",
    id: "epic-reviewer",
    kind: "Read-only",
    job: "Checks each epic for what, why, who, scope and success, and whether its stories add up to the goal with no gap or overlap. Quotes the text and proposes the rewrite; never edits.",
    reads: "The epic, its stories and the product's PRD",
    makes: "A findings report, epic by epic",
  },
  {
    name: "Story reviewer",
    id: "story-reviewer",
    kind: "Read-only",
    job: "Checks each story for its persona, what and why, testable acceptance criteria, the unhappy paths, INVEST and not too much how. Every finding comes with the rewritten text.",
    reads: "The stories, their epic and the product's PRD",
    makes: "A findings report, story by story",
  },
].map((agent) => ({ ...agent, href: `${REPO}/.claude/agents/${agent.id}.md` }));

export const backlogRulesHref = `${REPO}/docs/process/BACKLOG-REVIEW-RULES.md`;
