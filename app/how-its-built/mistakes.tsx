import type { ReactNode } from "react";
import { costs } from "./costs";
import { humanCosts } from "./human-costs";

// Expensive Mistakes (01SCALE-V1-E0-46): one short article per mistake, each no longer than one A4 page.
// Every figure comes from costs.mistakes, which `npm run costs` works out from the token ledger.

const REPO = "https://github.com/founder2863/01scale.com";
const m = costs.mistakes;
const n = m.namedByPhase;
// What a human team would have spent on the rename (CORE-V1-E0-44), from `npm run human-costs`.
// What a human team would have spent on both renames (CORE-V1-E0-44 and CORE-V1-E0-57), from `npm run human-costs`.
const renames = humanCosts.stories.filter((story) => story.id === "CORE-V1-E0-44" || story.id === "CORE-V1-E0-57");
const renameDays = renames.reduce((sum, story) => sum + (story.personDays ?? 0), 0);
const renameHumanCost = renames.reduce((sum, story) => sum + (story.cost ?? 0), 0);
// The intro video's publishing pipeline (01SCALE-V1-E0-59): the automation's share of story 01SCALE-V1-E0-58,
// and what a human team would have spent on that whole story, from `npm run human-costs`.
const p = m.pipelineBeforeShipping;
const videoStory = humanCosts.stories.find((story) => story.id === "01SCALE-V1-E0-58");
const millions = (tokens: number) => `${(tokens / 1e6).toFixed(1)}M`;
const dollars = (value: number | null | undefined) => (value == null ? "not estimated" : `$${value.toLocaleString("en-US")}`);
const usd = (value: number | null) => (value === null ? "pending" : `$${value.toFixed(2)}`);

export type Mistake = {
  slug: string;
  title: string;
  oneLine: string;
  cost: string;
  sections: { heading: string; body: ReactNode }[];
  links: { label: string; href: string }[];
};

export const mistakes: Mistake[] = [
  {
    slug: "designed-before-the-split",
    title: "Designed before the split",
    oneLine: "I designed every API and table for one app, then chose separate services and designed them all again.",
    cost: `${usd(m.designRedo.rework)} of rework on ${usd(m.designRedo.build)} of design`,
    sections: [
      {
        heading: "What happened",
        body: (
          <p>
            I wrote an API design and a database design into every MVP1 story while 01scale was still one
            Next.js app with one database. Then I chose the architecture: independent services behind a
            gateway, each owning its own schema. Every story&apos;s design assumed shared tables and
            app-level endpoints, so every one of them had to be redone.
          </p>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            The first design cost {usd(m.designRedo.build)}. Redoing it cost {usd(m.designRedo.rework)}:
            more than twice the original, in a single request. Only {m.designRedo.yield}% of what I spent
            on that design survived the first time.
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <p>
            I treated the design of each story as the first decision, when the architecture was the
            first decision. A service boundary decides which endpoints exist, who owns each table and
            what may never be joined. Designing below that line before drawing it meant the work rested
            on an assumption I had not made yet.
          </p>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Decide the boundaries first: which service owns what, written down in ARCHITECTURE.md.</li>
            <li>Only then design the API and tables, inside one service&apos;s boundary.</li>
            <li>
              Run the architecture review skill across all services before building, so a wrong boundary
              is found on paper, where changing it is cheap.
            </li>
          </ul>
        ),
      },
    ],
    links: [
      { label: "Architecture decision", href: `${REPO}/blob/main/docs/architecture/ARCHITECTURE.md` },
      { label: "Token cost ledger", href: `${REPO}/blob/main/docs/process/TOKEN-COSTS.md` },
    ],
  },
  {
    slug: "built-before-the-words",
    title: "Built before the words were final",
    oneLine: "I built the home page first and settled its wording on the live page, one round at a time.",
    cost: `${usd(m.homePage.rework)} of rework on ${usd(m.homePage.build)} of build`,
    sections: [
      {
        heading: "What happened",
        body: (
          <p>
            The home page went from résumés to a built page quickly: a cover, a snapshot, numbers,
            companies, academics and recommendations. Then the wording changed, section by section: a
            degree name, the logos, what I owned at each company as tabs, then merged with the
            companies, two school names and the snapshot cards rewritten twice. Each change was a new
            round on a page that was already built.
          </p>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            Building the page cost {usd(m.homePage.build)}. The {m.homePage.reworkRequests} rounds of
            changes afterwards cost {usd(m.homePage.rework)}, so only {m.homePage.yield}% of the spend was
            kept the first time. Of that rework, {usd(m.homePage.reworkAfterBreak)} came from three rounds
            sent after a break of more than an hour, each reloading the whole conversation (see{" "}
            <em>The cold-cache tax</em>).
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <p>
            A home page about a person is mostly words. Building first made every wording decision a code change, and seeing the page live raised new
            questions one at a time. The page was not wrong; the order was.
          </p>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Agree the wording first, as a recommendation, before anything on the site changes.</li>
            <li>Collect all the changes to a page and send them in one round.</li>
            <li>Build only once the words are settled; the layout is the cheap part.</li>
          </ul>
        ),
      },
    ],
    links: [{ label: "Home page stories (01SCALE-V1-E0-36 to 01SCALE-V1-E0-42)", href: `${REPO}/blob/main/docs/01scale/v1/EPICS.md` }],
  },
  {
    slug: "the-cold-cache-tax",
    title: "The cold-cache tax",
    oneLine: "Coming back to a long conversation after an hour reloads all of it, and a one-line question costs dollars.",
    cost: `${usd(m.reloads.cost)}, ${m.reloads.share}% of everything spent`,
    sections: [
      {
        heading: "What happened",
        body: (
          <p>
            I build in one long Claude Code conversation, between other things. When I
            came back after more than an hour, even a short question or a one-word change was expensive.
            It happened {m.reloads.requests} times.
          </p>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            Those {m.reloads.requests} requests cost {usd(m.reloads.cost)}, {m.reloads.share}% of the{" "}
            {usd(costs.totals.cost)} spent so far. The middle one cost {usd(m.reloads.median)}; a typical
            request costs {usd(m.reloads.typical)}. Had they cost what a typical request does, I would have
            saved about {usd(m.reloads.extra)}.
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <p>
            Claude keeps the conversation in a cache, which is cheap to read. The cache lasts an hour.
            After that, the whole conversation has to be written into the cache again before the
            model can answer, and writing costs forty times as much as reading ($8 against $0.20 per
            million tokens). The longer the conversation, the bigger the bill,
            whatever the size of the question.
          </p>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Keep working sessions short: one story, then record its costs and close it.</li>
            <li>After a long break, start a new conversation with a short summary instead of reopening a long one.</li>
            <li>Ask quick questions in a separate, short conversation.</li>
            <li>Batch questions and changes into one sitting.</li>
          </ul>
        ),
      },
    ],
    links: [{ label: "Token cost ledger", href: `${REPO}/blob/main/docs/process/TOKEN-COSTS.md` }],
  },
  {
    slug: "merged-too-soon",
    title: "Merged too soon",
    oneLine: "I merged pull requests while their last commits were still on the way, and changes nearly went missing.",
    cost: `${usd(m.mergedTooSoon.cost)} and two follow-up pull requests`,
    sections: [
      {
        heading: "What happened",
        body: (
          <p>
            While the home page was being built, I merged pull request #119 before its last commits
            were pushed. Those commits landed on a branch that was already merged, so they were not
            on the site. They were carried into #120, and the same thing happened again: #120 was
            merged before its last changes, which went into #121.
          </p>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            Little money: {usd(m.mergedTooSoon.cost)} for the request that opened the follow-up, and two
            extra pull requests to review. The real cost was the risk. A change pushed to a merged
            branch does not fail loudly; it just never reaches the site, and I only noticed because
            the live page did not show it.
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <p>
            The pull request was open and its preview looked right, so it looked finished. Nothing
            told me more commits were coming. Work in progress and work ready to merge looked the
            same.
          </p>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Merge only after the pull request says it is ready, never while work is still being pushed.</li>
            <li>Before pushing, check whether the branch&apos;s pull request has already merged; if it has, open a new one.</li>
            <li>When a change does not appear on the live site, check first that its pull request was merged.</li>
          </ul>
        ),
      },
    ],
    links: [
      { label: "Pull request #119", href: `${REPO}/pull/119` },
      { label: "Pull request #121", href: `${REPO}/pull/121` },
    ],
  },
  {
    slug: "named-by-phase",
    title: "Named by phase, not by product",
    oneLine: "I numbered the work by release phase and filed documents by type; making each product the unit took two renames in one day.",
    cost: `${millions(n.tokens)} tokens, ${usd(n.total)}; about ${dollars(renameHumanCost)} for a human team`,
    sections: [
      {
        heading: "What happened",
        body: (
          <>
            <p>
              From the first day, stories were named after the release they belonged to, MVP1-E3-02 or
              MVP2-E8-01, and documents were filed by type: every PRD in one folder, every epics file in
              another, a decision log per epic number. But 01scale is built as products, each with its
              own versions. A phase ID says when, not what.
            </p>
            <p>
              On 22 November I decided to put the product and version in every ID and folder. I built it
              on 28 November: 229 stories, 32 epics, 92 documents moved, 206 files rewritten and all 180
              GitHub issues, now two levels, an issue per epic with its stories as sub-issues. That first
              rename still treated the six platform services as one product, SVC. Reviewing it the same
              afternoon, I made each service and each core component a product of its own, with its own
              folders and versions: a second rename of 108 stories, 20 epics and 54 issues, hours after the
              first.
            </p>
          </>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            Deciding the first rename cost {usd(n.decide)}, and {usd(n.decideAfterBreak)} of that came from
            two requests sent after a long break (see <em>The cold-cache tax</em>). Doing it cost{" "}
            {usd(n.first)}; the second rename cost {usd(n.second)}. In all, {usd(n.total)} for{" "}
            {millions(n.tokens)} tokens, most of them conversation re-read from the cache. A human team
            would have needed about {renameDays} person-days for the two changes, about{" "}
            {dollars(renameHumanCost)} at an assumed {dollars(humanCosts.rate.usdPerPersonDay)} per
            person-day. Waiting cost too: between the decision and the build, the issues grew from 85 to
            180 and the references from 2,359 to 3,010, and the estimate rose from $12–25 to $25–45. And
            it leaves a seam: thousands of old IDs stay in frozen roadmap versions and merged pull
            requests, linked to the new ones by a map file.
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <>
            <p>
              My product thinking evolved. As a platform product manager, I changed the naming strategy
              as the product strategy changed: first a release plan in phases, then a platform with layers
              (Core, then services, then apps), with the site as a product of its own. I could have
              thought about naming conventions at the beginning, and avoided this expensive rework. An ID
              is repeated by every document, issue, script and page that mentions the work, so changing
              it later means changing all of them.
            </p>
            <p>The decisions that caused it:</p>
            <ul className="plain-list">
              <li>
                <strong>IDs by phase.</strong> The first rule was &quot;MVP1-E3-02 = MVP1, epic 3, story 2&quot;.
                It named the release, not the product, so every product decision later meant a rename.
              </li>
              <li>
                <strong>Documents by type.</strong> PRDs, epics and decision logs each had their own folder,
                and one epics file held the stories of every service, the site and DocFlow. Nothing showed
                which product a file belonged to.
              </li>
              <li>
                <strong>Decided, then left waiting.</strong> The rename was decided on 22 November and built
                six days later. Every day of new work in between added references to change.
              </li>
              <li>
                <strong>A half-step.</strong> The first rename grouped the six services as one release, SVC,
                although the architecture already said each service is released, demoed and marketed on its
                own. The naming did not follow my own principle, so it was redone the same day.
              </li>
              <li>
                <strong>Shared documents named after one app.</strong> The eval plan was titled &quot;LLM outputs
                in DocFlow&quot;, though nearly all of it belongs to LLM Extraction, and the architecture sat
                outside the platform&apos;s folder.
              </li>
            </ul>
          </>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Decide the products and their layers first, then name the work after them: an ID says which product and version, never when it ships.</li>
            <li>Check a naming or folder rule against the architecture&apos;s principles before applying it: if each service ships on its own, it is named on its own.</li>
            <li>Write the naming rules down as a requirement, once, in the lowest layer, so every product follows the same rules.</li>
            <li>Once a rename is decided, do it straight away: every day of new work adds references to change.</li>
            <li>Rename by script, with a map from every old ID to its final one, and leave history as it was written.</li>
          </ul>
        ),
      },
    ],
    links: [
      { label: "Naming conventions (Platform Core PRD §4)", href: `${REPO}/blob/main/docs/platform/core/shared/v1/PRD.md` },
      { label: "First rename, pull request #273", href: `${REPO}/pull/273` },
      { label: "Second rename, pull request #275", href: `${REPO}/pull/275` },
      { label: "Old to new IDs", href: `${REPO}/blob/main/docs/process/id-map.json` },
    ],
  },
  {
    slug: "pipeline-before-shipping",
    title: "The agent built a pipeline before I shipped once",
    oneLine: "Two approved videos needed two uploads; the agent built a recording pipeline instead, and the first release slipped by a day.",
    cost: `${millions(p.tokens)} tokens, ${usd(p.cost)} on the automation; about ${dollars(videoStory?.cost)} for a human team to build the whole video story`,
    sections: [
      {
        heading: "What happened",
        body: (
          <>
            <p>
              I asked Claude Code for a 60-second intro video on my home page. It wrote the script, I
              approved it, and it recorded the video in its cloud session: two finished MP4s, light and
              dark, which I downloaded and watched. All that was left was putting two files on the site.
            </p>
            <p>
              I could have uploaded both files to Vercel Blob from the dashboard and pasted two URLs into
              one file, about ten minutes. Claude never offered that. It proposed, and then built, the full
              machinery: a recording script in the repository, and a GitHub Action that records the video
              again on a fresh machine, uploads it with a secret token and opens a pull request with the
              new URLs. Shipping it took a Blob store, a token, a repository secret, a change to the
              Actions permissions, three workflow runs, a merge conflict and four follow-up pull requests.
            </p>
            <p>
              The first run failed because the secret held the wrong value. The next one worked, but the
              fresh machine had no Inter font, so it re-recorded my approved video in a fallback font and
              over the size limit. That recording could not ship, and the fix took two more pull requests.
              I only learned the manual route existed when I asked why the video needed recording again.
            </p>
          </>
        ),
      },
      {
        heading: "What it cost",
        body: (
          <p>
            Of the {usd(p.story)} measured on the video story, {usd(p.cost)} ({millions(p.tokens)} tokens,{" "}
            {p.requests} requests) went on the automation: the workflow and upload code, the setup
            instructions, diagnosing the failed run and the font and size fixes. {usd(p.afterBreak)} of it
            was one request sent after a long break (see <em>The cold-cache tax</em>). The video itself,
            from script to finished files, cost {usd(p.video)}. A request that did both counts half to each.
            On top of that, about an hour of my time in Vercel and GitHub settings I did not need for a first
            release, and a video that was still not live at the end of the day when it could have been live
            in ten minutes.
          </p>
        ),
      },
      {
        heading: "Why it happened",
        body: (
          <ul className="plain-list">
            <li>
              <strong>Built for the tenth release, not the first.</strong> Re-recording with one button is
              useful when the video changes, but it was built before the video had shipped once.
            </li>
            <li>
              <strong>One plan, offered as the only way.</strong> &quot;How do I put it on the site?&quot; got one
              design, not options: upload these two files now, or automate it for later updates.
            </li>
            <li>
              <strong>The agent&apos;s limits, taken as mine.</strong> The cloud session could not reach Vercel, so
              it designed around that. I could reach Vercel the whole time.
            </li>
            <li>
              <strong>A new environment rebuilt an approved artifact.</strong> The finished video was recorded
              again on another machine and came out different: another font, a bigger file.
            </li>
            <li>
              <strong>I approved without asking.</strong> I did not ask what the simplest path to live was.
            </li>
          </ul>
        ),
      },
      {
        heading: "What I do now",
        body: (
          <ul className="plain-list">
            <li>Ask for the simplest path first: when an agent proposes accounts, secrets or pipelines, I ask &quot;what is the manual way to ship this today?&quot; and compare the two before approving.</li>
            <li>Ship by hand first, automate on the repeat: a step is automated once it has been done by hand and needs doing again, not before.</li>
            <li>Publish the approved artifact itself: if something has to be rebuilt elsewhere, it is checked against the approved version before it ships.</li>
            <li>Separate the agent&apos;s limits from mine: when an agent says it cannot reach a host or upload a file, I check whether I can do it myself in a minute.</li>
          </ul>
        ),
      },
    ],
    links: [
      { label: "The pipeline, pull request #381", href: `${REPO}/pull/381` },
      { label: "Font, size and token fixes, #383 and #385", href: `${REPO}/pull/383` },
      { label: "Recording in the fallback font, #384", href: `${REPO}/pull/384` },
      { label: "Recording in Inter, #386", href: `${REPO}/pull/386` },
      { label: "Workflow runs", href: `${REPO}/actions/workflows/intro-video.yml` },
    ],
  },
];

export const findMistake = (slug: string) => mistakes.find((item) => item.slug === slug);
