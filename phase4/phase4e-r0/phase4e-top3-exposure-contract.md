# Phase 4E frozen BM25 Top3 exposure

The official frozen BM25 implementation ranks the full 26,262-skill corpus to
Top50. B1 and B3 pass exactly `rank[0]`, `rank[1]`, and `rank[2]` to the
unchanged SR-Agents `DirectEngine`, in that order. B0 and B2 pass only
`rank[0]`.

`DirectEngine` extracts each supplied skill's unchanged `content` field and the
official prompt builder forms the following deterministic user-prefix shape:

```text
Relevant Skill:
<rank-1 content>
---
<rank-2 content>
---
<rank-3 content>

<unchanged official task prompt>
```

The separators and list order clearly preserve the three ranks. There is no
reranker, merge, deletion, generated summary, embedding retrieval, or TopK
variant. This document specifies structure only; no benchmark question or
skill content was read for R0.
