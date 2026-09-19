# Failure analysis

| Failure mode | Current behavior | Mitigation / next step |
|---|---|---|
| Distant semantic paraphrase | May return no result | Reformulate query; compare local embeddings later |
| Duplicate note titles | Backlink may match both titles | Prefer path-qualified links; add ambiguity reporting |
| Very large vault | Re-indexes on every call | Add mtime-aware incremental cache and benchmark |
| Heading renamed | Exact heading read fails | Error lists available headings; search again |
| Malformed UTF-8 | Replacement characters appear | Preserve availability and surface source path |
| Note over 25k characters | Response is truncated | Request one heading or paginate search first |
| Private attachments | Not indexed | Keep attachments excluded; add opt-in extractors only with explicit scope |
| Client ignores annotations | Read-only hint offers no protection | Enforce the boundary in code: no mutation tools and safe path resolution |

