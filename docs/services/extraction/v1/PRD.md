# PRD — LLM Extraction V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links
| Evals | [`EVALS.md`](EVALS.md) | |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
LLM Extraction is the platform service that reads a document and returns what it says as structured fields. In DocFlow it turns an uploaded invoice into the vendor, dates, amounts and line items.

In version 1 it sends the document to Claude once, with a versioned prompt and a strict output schema. Every value comes back with how confident the model is, the page it is on and the exact text it was read from.

It does not trust the model on its own word. The answer must fit the schema, the numbers must add up, the dates must make sense and every quote must really be in the document. Anything that fails, or that the model is unsure about, is flagged for a person to check.

## Why it exists
| Reason | In plain terms |
|---|---|
| One way to read documents | Every app that needs data from a document uses the same service, the same checks and the same measured quality, instead of each writing its own prompts. |
| Honest about what it does not know | Flagging the uncertain fields lets a person check a few values instead of all of them, and keeps silent mistakes out of the results. |
| Evidence for every value | A page and a quote with every value means a person can verify it in seconds, and a hallucinated value fails the quote check. |
| Measured, not guessed | Each job records its model, prompt version, tokens, cost and time, and the eval set measures accuracy before any prompt or model change ships. |

## What is in this version
**In scope**

- Read one document of up to 10 pages (PDF, PNG or JPEG) into the invoice v1 fields, including scanned PDFs and photos, which are read by OCR
- 'No text found' when a document has no readable text
- A confidence score, page and quote for every value
- Rule checks: amounts, dates, currency, required fields and quotes
- Flag fields below the threshold or failing a check, with reasons
- Retry temporary failures twice, then fail with a plain-language message
- Re-run the rule checks on corrected values
- Cost, tokens and time per job, and a recent-jobs view for the admin

**Not in this version**

- Several documents in parallel, and an orchestrated pipeline on AWS Lambda: `EXTRACTION-V2-E9-02`
- A second model judging the first: `EXTRACTION-V2-E10`
- Enriching vendor details from the web: `EXTRACTION-V2-E11-01`
- Document types other than invoices: a later version, with a new schema and prompt
- Correcting values: that is the Human Review service
