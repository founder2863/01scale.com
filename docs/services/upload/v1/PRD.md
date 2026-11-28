# PRD — Upload V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
Upload is the platform service that takes a file from a person's browser or an app's server and keeps it safely, so other services can use it. In DocFlow it is the step where an invoice comes in.

The file goes straight from the browser to a private AWS S3 bucket using a link that works for 5 minutes and only for that one file. Upload never handles the bytes on the way in, so large files cost it nothing.

Before anyone can use the file, Upload checks what actually arrived: the right size, a real PDF, PNG or JPEG rather than something renamed, and no more pages than the app allows. Only then is the file `ready`.

## Why it exists
| Reason | In plain terms |
|---|---|
| One safe way in for files | Every app and service that needs a document gets it the same way, with the same checks, instead of each building its own upload. |
| Files never touch the web servers | Sending straight to storage keeps uploads fast, avoids server time limits, and means a large file cannot slow anything else down. |
| Trust what is stored | A file is only usable after its size, type and pages are checked against its real content, so extraction never receives a renamed spreadsheet or a 200-page PDF. |
| Private by design | The bucket is never public. Each link works for one file, for 5 minutes, for its owner, so a forwarded link is useless. |

## What is in this version
**In scope**

- Upload a PDF, PNG or JPEG of up to 10 MB and 10 pages from a browser, on a computer or a phone, including the phone's camera
- Store JSON and CSV files for an app's server, such as DocFlow's results
- Check every file's real type, size and page count before it can be used
- View or download a stored file through a short-lived link
- List and delete your files
- Delete all of a person's files when their account is deleted
- Remove files after 30 days, and abandoned uploads after 24 hours

**Not in this version**

- Several files at once: the batch upload in `DOCFLOW-V2-E9-01` is built by the DocFlow app on top of this service
- Virus scanning, retention rules and resumable uploads for very large files: later versions of Upload
- Sharing a file with another person: not planned
- Reading what a document says: that is the LLM Extraction service
