# DocFlow service — UI components

> **Version 1 · The app that connects the services.** Status: page sections built in the DocFlow V1 prototype (`app/products/docflow/try`), against an in-browser mock; the app is designed, not built. Stories: `DOCFLOW-V1-E0-09`, `DOCFLOW-V1-E2-05`, `DOCFLOW-V1-E5-01`, `DOCFLOW-V1-E5-02`, `DOCFLOW-V1-E5-03`, `DOCFLOW-V1-E5-04`, `DOCFLOW-V1-E5-05`, `DOCFLOW-V1-E7-01`, `DOCFLOW-V1-E7-02`.

DocFlow's own page sections. Everything else on DocFlow's pages comes from the services' component packages. Built: every component is shown live, in each of its states, on the module's UI Components page.

## Rules

- DocFlow's pages are built from the services' components; DocFlow adds only the documents list and the results views.
- Same accessibility and size rules as every 01scale page.

## DocumentsList

*Page section.* My documents with name, date, status chip and the next action; an empty state with a sample invoice.

| Input | Type | Meaning |
|---|---|---|
| `pageSize` | number, optional | Default 20. |

**States:** Loading; Empty: 'Upload your first invoice' and the sample; Loaded; Failed: Retry.

**Calls:** `GET /documents`.

## JsonPreview

*Component.* The JSON with syntax highlighting and folding; usable on a phone.

| Input | Type | Meaning |
|---|---|---|
| `documentId` | string | The document. |

**States:** Loading; Shown, folded at the first level on phones; Not ready; Failed: Retry.

**Calls:** `GET /documents/{documentId}/outputs/json/preview`.

## CsvPreview

*Component.* The CSV as a table that scrolls inside its own box.

| Input | Type | Meaning |
|---|---|---|
| `documentId` | string | The document. |

**States:** Loading; Shown; Not ready; Failed: Retry.

**Calls:** `GET /documents/{documentId}/outputs/csv/preview`.

## ResultsFieldEditor

*Page section.* The results page's Edit beside each value. It places Review's `FieldDecision` component for that field, then refreshes the previews and checks. DocFlow adds no editing logic of its own.

| Input | Type | Meaning |
|---|---|---|
| `documentId` | string | The document. |
| `taskId` | string | Its Review task. |
| `locked` | boolean | From the outputs request. While locked, only the flagged fields are listed. |

**States:** Before payment: the flagged fields only, and how many more fields unlock after payment; Viewing; Editing (Review's component); Saved: previews refreshed; Check failed after saving: the warning; Failed: Retry.

**Calls:** `GET /documents/{documentId}/outputs`, Review `PATCH /tasks/{taskId}/fields/{fieldId}`, through Review's component.

## DownloadButtons

*Component.* Download JSON and Download CSV; 'Pay to download' while locked.

| Input | Type | Meaning |
|---|---|---|
| `documentId` | string | The document. |
| `locked` | boolean | From the outputs request. |

**States:** Locked; Unlocked; Working.

**Calls:** `GET /documents/{documentId}/outputs/{format}/download`.
