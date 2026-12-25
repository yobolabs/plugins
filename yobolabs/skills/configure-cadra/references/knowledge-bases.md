# Knowledge base uploads

Read before uploading documents to a CadraOS knowledge base.

## Knowledge bases

`cadra kb upload` is how documents get into a KB from outside the app. The KB MCP
endpoint is **read-only by design** — it searches and reads, it never uploads.

```bash
cadra kb upload "Team Docs" docs/                          # a folder → docs/a.md, docs/sub/b.md …
cadra kb upload <kbUuid> notes.md                          # one file → source_path notes.md
cadra kb upload <kbUuid> notes.md --replace <documentUuid> # new version of one document
cadra kb upload <kbUuid> docs/ --archived                  # keep out of default search
cadra kb upload <kbUuid> docs/ --dry-run                   # print the plan, send nothing
cadra kb docs <kbUuid>                                     # status: queued → ready
```

- **Text only:** `md txt csv json jsonl yaml yml log`, ≤ 4 MiB each. Anything else,
  hidden entries and `node_modules` are skipped with a one-line note.
- **Paths:** a folder is walked name-sorted and each file's `source_path` is relative
  to the folder's **parent** — the same path the app's folder drop records. A lone
  file uses its base name.
- **Output:** 4 uploads at a time, one line per file — `✓ path → documentUuid` or
  `✗ path → error_code (status)` — and exit 1 if any file failed.
- **Archive:** without `--archived` the server decides (AI session transcripts are
  archived, everything else is searchable); `--replace` keeps the document's setting.
- The KB argument is a uuid or a name (resolved like `cadra kb find`; an exact name
  wins, an ambiguous one refuses).

**Who can upload.** The key needs `knowledgeBase:update` **and** the key's creator must
still be an active member of the org holding `knowledgeBase:update` — rechecked on every
file, so a key never does more than the person who minted it. A system-provisioned key
(no creator) gets `403 api_key_has_no_owner`; a creator without the grant gets
`403 permission_denied`.

Upload queues ingestion; the document is searchable once `cadra kb docs` shows it
`ready`. Other codes: `scoped_not_found` (KB or `--replace` document not in the key's
org), `size_limit` (413), `credential_detected` (422, the file looks like it holds a
secret), `embedding_stamp_mismatch` (409), `service_updating` / `dependency_unavailable`
(503, retry).

**Server requirement.** The multipart upload on `POST /api/v1/knowledge-bases/{id}/documents`
is newer than the rest of the API. An origin without it answers the CLI with
`INSUFFICIENT_PERMISSIONS` (asking for `knowledgeBase:document_upload`) or
`INTERNAL_ERROR`; the CLI says so.
