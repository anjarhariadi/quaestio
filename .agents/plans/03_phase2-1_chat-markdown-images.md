# Feature: Phase 2.1 — Image Preview & Markdown Rendering for Chat

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

---

## Feature Description

Enhance the chat interface to show image source previews and render markdown-formatted responses. The LLM (`llama3.2:3b`) already returns markdown strings, and images are already stored as raw base64 in the PostgreSQL docstore. This is a pure UI/UX enhancement on both ends — no architecture changes, no new models, no new endpoints.

## User Story

As an **admin user**,
I want to **see image previews in source attributions and formatted markdown in chat responses**,
So that **I can visually verify image sources and read well-formatted answers without raw markdown syntax**.

## Problem Statement

1. **No image previews in sources**: `query_rag()` at `pipeline.py:94-102` only returns `content_preview` (first 200 chars of the Qdrant summary doc) — no base64 image data. The original image documents exist in the PostgreSQL docstore but are never fetched for the sources response.
2. **No `image_preview` field**: Frontend `SourceType` at `schema/chat.ts:6-11` has no field to receive image data, so even if backend returned it, the frontend would discard it.
3. **Plain-text chat bubbles**: `MessageList.tsx:33` renders `{msg.content}` directly — raw markdown syntax like `**bold**`, `## headings`, and code blocks are shown as literal text.
4. **No markdown renderer dependency**: `package.json` has no `react-markdown` or `remark-gfm`.

## Solution Statement

1. **Backend**: In `query_rag()`, after fetching `docs_with_scores` from Qdrant, extract the `doc_id` from each summary doc's metadata, batch-fetch the original documents from `retriever.docstore`, and for image-type sources, include the raw base64 string as `image_preview` in the source dict.
2. **Frontend schema**: Add optional `image_preview?: string` to `SourceType`.
3. **Frontend SourcePanel**: Render a collapsible `<details>/<summary>` with `<img>` when a source has `image_preview`.
4. **Frontend deps**: Install `react-markdown@10` + `remark-gfm@4`.
5. **Frontend MessageList**: Render assistant messages with `<ReactMarkdown>` + custom `components` prop for styled code blocks, headings, lists, and links — no Tailwind typography plugin needed.

## Feature Metadata

**Feature Type**: Enhancement
**Estimated Complexity**: Low
**Primary Systems Affected**: `backend/app/rag/pipeline.py`, `frontend-admin/src/features/chat/`
**Dependencies**: `react-markdown@10`, `remark-gfm@4`

---

## CONTEXT REFERENCES

### Relevant Codebase Files — YOU MUST READ THESE BEFORE IMPLEMENTING!

- `backend/app/rag/pipeline.py` (lines 63-107) — **Why**: `query_rag()` — the function that needs docstore fetching and `image_preview` injection into sources. Read the entire function.
- `backend/app/rag/retriever.py` (lines 36-43) — **Why**: `init_retriever()` shows how the retriever exposes `.docstore` (the `MultiVectorRetriever` wraps `SqlByteStore` via `create_kv_docstore`). Used for `retriever.docstore.mget()`.
- `backend/app/rag/retriever.py` (lines 89-98) — **Why**: `add_documents_to_retriever()` shows how `doc_id` keys are stored in summary doc metadata (`metadata = {id_key: img_ids[i], "type": "image", ...}`) and how originals are stored in docstore (`retriever.docstore.mset(list(zip(img_ids, img_docs)))`). This is the inverse of what we need.
- `frontend-admin/src/features/chat/schema/chat.ts` (lines 1-17) — **Why**: `SourceType` interface — must add `image_preview?: string` field.
- `frontend-admin/src/features/chat/components/SourcePanel.tsx` (lines 1-39) — **Why**: Renders source cards — must add collapsible `<img>` when `image_preview` exists.
- `frontend-admin/src/features/chat/components/MessageList.tsx` (lines 1-39) — **Why**: Renders chat bubbles as plain text — must replace with `ReactMarkdown` for assistant messages.
- `frontend-admin/package.json` (lines 1-46) — **Why**: Must add `react-markdown` and `remark-gfm` to dependencies.
- `frontend-admin/src/features/chat/api/chat.ts` (lines 1-12) — **Why**: Shows that `sendAdminChatApi` returns `ChatResponse` which has `sources?: SourceType[]`. No changes needed here.

### No New Files to Create

All changes are modifications to existing files:
- UPDATE `backend/app/rag/pipeline.py`
- UPDATE `frontend-admin/src/features/chat/schema/chat.ts`
- UPDATE `frontend-admin/src/features/chat/components/SourcePanel.tsx`
- UPDATE `frontend-admin/src/features/chat/components/MessageList.tsx`
- UPDATE `frontend-admin/package.json` (via npm install, not manual edit)

### Relevant Documentation

- [react-markdown v10 README](https://github.com/remarkjs/react-markdown)
  - **Specific section**: "Use custom components (syntax highlight)" — shows the `components` prop pattern for overriding markdown element rendering
  - **Specific section**: "Appendix B: Components" — shows the full list of component keys (`h1`, `h2`, `p`, `code`, `pre`, `ol`, `ul`, `li`, `a`, `img`, `blockquote`, etc.)
  - **Why**: Required for rendering markdown in chat bubbles with custom styling

- [remark-gfm v4 README](https://github.com/remarkjs/remark-gfm)
  - **Specific section**: "Use" — shows `unified().use(remarkGfm)` pattern
  - **Why**: Required for GitHub Flavored Markdown support (tables, tasklists, strikethrough, autolink literals, footnotes)

### Patterns to Follow

**shadcn/ui Card Pattern (from SourcePanel.tsx and card.tsx):**
```tsx
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

// In component:
{source.image_preview && source.type === "image" && (
  <details className="mt-2">
    <summary className="cursor-pointer text-xs text-muted-foreground hover:text-foreground">
      Show image
    </summary>
    <img
      src={`data:image/jpeg;base64,${source.image_preview}`}
      alt="Source image"
      className="mt-1 max-h-64 w-full rounded border object-contain"
    />
  </details>
)}
```

**react-markdown components prop pattern (from react-markdown docs):**
```tsx
import ReactMarkdown from "react-markdown"

<ReactMarkdown
  remarkPlugins={[remarkGfm]}
  components={{
    code({ className, children, ...props }) {
      const match = /language-(\w+)/.exec(className || "")
      const isInline = !match
      return isInline ? (
        <code className="rounded bg-muted-foreground/20 px-1 py-0.5 text-xs" {...props}>
          {children}
        </code>
      ) : (
        <pre className="overflow-x-auto rounded bg-muted-foreground/10 p-3 text-xs">
          <code className={className} {...props}>{children}</code>
        </pre>
      )
    },
  }}
>
  {markdownContent}
</ReactMarkdown>
```

**Naming Conventions (from existing plans):**
- Files/folders: `kebab-case` for directories, `PascalCase` for component files, `camelCase` for utility files
- Components: `PascalCase` (e.g., `SourcePanel`, `MessageList`)
- Functions: `camelCase` (e.g., `query_rag`)
- Types/interfaces: `PascalCase` with `Type` suffix when needed (e.g., `SourceType`)
- CSS classes: Tailwind utility classes only (no custom CSS files)

**Error Handling Pattern:**
- Backend: exceptions from vectorstore/docstore caught gracefully, returning friendly messages
- Frontend: errors shown via mutation's error state or inline error messages
- No logging module usage in backend currently

**Python Docstore Access Pattern:**
```python
# MultiVectorRetriever exposes .docstore as a key-value store
# mget returns list of Documents (or None for missing keys)
# id_key is "doc_id" — stored in metadata of each summary doc
doc_ids = [doc.metadata.get("doc_id") for doc, _ in docs_with_scores]
valid_ids = [did for did in doc_ids if did]
originals = {}
if valid_ids:
    fetched = retriever.docstore.mget(valid_ids)
    for did, orig in zip(valid_ids, fetched):
        originals[did] = orig
```

**GOTCHA**: `docstore.mget()` may return `None` for keys that don't exist. Always check `if original and hasattr(original, 'page_content')` before accessing `.page_content`. The `page_content` for images is a base64 string (or bytes — decode if needed).

**GOTCHA**: The `retriever.invoke(q)` call inside the chain (line 84) already fetches from docstore internally — that call is for building the LLM prompt. The sources list at line 94-102 is built from `docs_with_scores` (raw Qdrant results), which only have summary text. The docstore fetch we're adding is ONLY for enriching the sources list, NOT for the LLM prompt.

**GOTCHA**: The `ChatResponse` Pydantic model in `chat.py:14-17` uses `sources: Optional[List[Dict[str, Any]]] = None` — it's a loose dict, not a typed model. This means any extra fields (including `image_preview`) pass through automatically without backend schema changes. Only the frontend `SourceType` interface needs updating.

---

## IMPLEMENTATION PLAN

### Phase 1: Backend — Add `image_preview` to Sources

Fetch original documents from the docstore and include base64 image data in the sources response.

### Phase 2: Frontend — Schema + Dependencies

Update the `SourceType` interface and install markdown renderer dependencies.

### Phase 3: Frontend — SourcePanel Image Rendering

Render collapsible `<img>` tags for image-type sources.

### Phase 4: Frontend — Markdown Chat Bubbles

Replace plain-text assistant message rendering with `ReactMarkdown` + custom components.

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task 1: UPDATE `backend/app/rag/pipeline.py` — Add docstore fetching and `image_preview` to sources

- **IMPLEMENT**: In `query_rag()`, after the existing `docs_with_scores` loop (lines 94-102), replace the sources list comprehension with an enhanced version that:
  1. Collects `doc_id` from each summary doc's metadata
  2. Batch-fetches originals from `retriever.docstore.mget()`
  3. For image-type sources, includes the original document's base64 `page_content` as `image_preview`

- **PATTERN**: Docstore access pattern documented in CONTEXT REFERENCES above

- **IMPORTS**: No new imports needed — `Document` from `langchain_core.documents` is already imported at line 3, and it's used for type hints in the mget return value

- **CODE TO WRITE** (replace lines 94-102):
  ```python
      docstore = retriever.docstore
      doc_ids = [doc.metadata.get("doc_id") for doc, _ in docs_with_scores]
      originals = {}
      if any(doc_ids):
          valid_ids = [did for did in doc_ids if did]
          fetched = docstore.mget(valid_ids)
          for did, orig in zip(valid_ids, fetched):
              originals[did] = orig
  
      sources = []
      for doc, score in docs_with_scores:
          source = {
              "content_preview": doc.page_content[:200],
              "type": doc.metadata.get("type", "text"),
              "document": doc.metadata.get("filename", "unknown"),
              "score": round(score, 4),
          }
          if source["type"] == "image":
              doc_id = doc.metadata.get("doc_id")
              original = originals.get(doc_id)
              if original and hasattr(original, 'page_content'):
                  img = original.page_content
                  if isinstance(img, bytes):
                      img = img.decode("ascii", errors="ignore")
                  source["image_preview"] = img.strip()
          sources.append(source)
  ```

- **GOTCHA**: The `docstore` is the `MultiVectorRetriever`'s internal docstore (a `create_kv_docstore` wrapper). Its `mget()` returns a list of `Document` objects (or `None` for missing keys) in the same order as the input keys list. The `zip(valid_ids, fetched)` preserves this ordering.

- **GOTCHA**: Some summary docs may not have `doc_id` in metadata (e.g., if they came from a different ingestion run). Always guard with `doc.metadata.get("doc_id")` — never assume the key exists.

- **GOTCHA**: The `page_content` for images is stored as a Python `str` (base64 string) but may occasionally be `bytes`. Use `isinstance(img, bytes)` to safely decode.

- **VALIDATE**: `cd backend && python -c "from app.rag.pipeline import query_rag; print('import OK')"` (confirms no syntax errors). Also `cd backend && pytest tests/ -x -q` (existing tests pass).

### Task 2: UPDATE `frontend-admin/src/features/chat/schema/chat.ts` — Add `image_preview` field

- **IMPLEMENT**: Add optional `image_preview?: string` field to the `SourceType` interface

- **CODE** (replace lines 6-11):
  ```typescript
  export interface SourceType {
    content_preview: string
    type: string
    document: string
    score: number
    image_preview?: string
  }
  ```

- **VALIDATE**: `cd frontend-admin && npx tsc --noEmit` (type-check passes)

### Task 3: INSTALL `react-markdown` and `remark-gfm` in frontend-admin

- **IMPLEMENT**: Install the markdown renderer and GFM plugin

- **COMMANDS**:
  ```bash
  cd frontend-admin && npm install react-markdown remark-gfm
  ```

- **GOTCHA**: Both packages ship with TypeScript types — no `@types/react-markdown` or `@types/remark-gfm` needed. The `react-markdown@10` package requires React 18+. The project uses React 19.2.6, which is compatible.

- **VALIDATE**: `npm ls react-markdown remark-gfm` — both appear in the dependency tree without peer dependency warnings

### Task 4: UPDATE `frontend-admin/src/features/chat/components/SourcePanel.tsx` — Add image preview rendering

- **IMPLEMENT**: For each source card, if `source.image_preview` is present AND `source.type === "image"`, render a collapsible `<details>` element with an `<img>` tag showing the base64 image

- **PATTERN**: shadcn Card pattern + Tailwind utility classes

- **IMPORTS**: No new imports needed

- **CODE** (add inside `<CardContent>`, after the `<p>` tag at line 31-33):
  ```typescript
            {source.image_preview && source.type === "image" && (
              <details className="mt-2">
                <summary className="cursor-pointer text-xs text-muted-foreground hover:text-foreground">
                  Show image
                </summary>
                <img
                  src={`data:image/jpeg;base64,${source.image_preview}`}
                  alt="Source image"
                  className="mt-1 max-h-64 w-full rounded border object-contain"
                />
              </details>
            )}
  ```

- **GOTCHA**: The `data:image/jpeg;base64,` prefix assumes JPEG. The images ingested by `unstructured` partition are typically JPEG/PNG. If other formats are used, this may need updating — but for now, JPEG is the standard output from `partition_pdf` with `hi_res` strategy.

- **GOTCHA**: Large base64 strings can bloat the DOM. The `<details>` element keeps images collapsed by default. The `max-h-64` and `object-contain` prevent oversized images from breaking layout.

- **VALIDATE**: `cd frontend-admin && npx tsc --noEmit` (type-check passes)

### Task 5: UPDATE `frontend-admin/src/features/chat/components/MessageList.tsx` — Render markdown in assistant messages

- **IMPLEMENT**: Replace the plain-text `{msg.content}` rendering for assistant messages with `<ReactMarkdown>` using the `remarkPlugins` and custom `components` prop. Keep user messages as plain text.

- **PATTERN**: react-markdown `components` prop pattern for custom styled elements

- **IMPORTS** (add at top of file):
  ```typescript
  import ReactMarkdown from "react-markdown"
  import remarkGfm from "remark-gfm"
  ```

- **CODE** (replace line 33 `{msg.content}` with markdown rendering):
  ```typescript
            {msg.role === "assistant" ? (
              <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                components={{
                  code({ className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || "")
                    const isInline = !match
                    return isInline ? (
                      <code
                        className="rounded bg-muted-foreground/20 px-1 py-0.5 text-xs font-mono"
                        {...props}
                      >
                        {children}
                      </code>
                    ) : (
                      <pre className="overflow-x-auto rounded bg-muted-foreground/10 p-3 text-xs font-mono">
                        <code className={className} {...props}>{children}</code>
                      </pre>
                    )
                  },
                  a({ href, children, ...props }) {
                    return (
                      <a
                        href={href}
                        className="text-primary underline underline-offset-2 hover:text-primary/80"
                        target="_blank"
                        rel="noopener noreferrer"
                        {...props}
                      >
                        {children}
                      </a>
                    )
                  },
                  h1({ children, ...props }) {
                    return <h1 className="mb-2 mt-4 text-lg font-bold" {...props}>{children}</h1>
                  },
                  h2({ children, ...props }) {
                    return <h2 className="mb-2 mt-3 text-base font-bold" {...props}>{children}</h2>
                  },
                  h3({ children, ...props }) {
                    return <h3 className="mb-1 mt-2 text-sm font-bold" {...props}>{children}</h3>
                  },
                  ul({ children, ...props }) {
                    return <ul className="mb-2 list-disc pl-5" {...props}>{children}</ul>
                  },
                  ol({ children, ...props }) {
                    return <ol className="mb-2 list-decimal pl-5" {...props}>{children}</ol>
                  },
                  li({ children, ...props }) {
                    return <li className="mb-0.5" {...props}>{children}</li>
                  },
                  p({ children, ...props }) {
                    return <p className="mb-2 last:mb-0" {...props}>{children}</p>
                  },
                  blockquote({ children, ...props }) {
                    return (
                      <blockquote
                        className="mb-2 border-l-2 border-muted-foreground/30 pl-3 text-muted-foreground"
                        {...props}
                      >
                        {children}
                      </blockquote>
                    )
                  },
                  table({ children, ...props }) {
                    return (
                      <div className="mb-2 overflow-x-auto">
                        <table className="w-full border-collapse text-xs" {...props}>{children}</table>
                      </div>
                    )
                  },
                  th({ children, ...props }) {
                    return (
                      <th className="border border-muted-foreground/20 bg-muted px-2 py-1 text-left font-medium" {...props}>
                        {children}
                      </th>
                    )
                  },
                  td({ children, ...props }) {
                    return (
                      <td className="border border-muted-foreground/20 px-2 py-1" {...props}>
                        {children}
                      </td>
                    )
                  },
                  hr(props) {
                    return <hr className="my-3 border-muted-foreground/20" {...props} />
                  },
                }}
              >
                {msg.content}
              </ReactMarkdown>
            ) : (
              msg.content
            )}
  ```

- **GOTCHA**: The `components` prop replaces default HTML element rendering. Every element type that appears in the markdown output must have a corresponding component key, OR you must not override it. The code above overrides: `code`, `a`, `h1`, `h2`, `h3`, `ul`, `ol`, `li`, `p`, `blockquote`, `table`, `th`, `td`, `hr`. Elements like `em`, `strong`, `br`, `img` are NOT overridden — they use react-markdown's safe defaults.

- **GOTCHA**: The `remarkGfm` plugin is required for table rendering. Without it, GFM tables are treated as plain text. Also enables strikethrough (`~~text~~`), tasklists (`- [x] done`), and autolink literals (`www.example.com`).

- **GOTCHA**: Since the assistant message `<div>` now contains the ReactMarkdown component instead of plain text, it's still wrapped in the same `max-w-[80%] rounded-lg px-4 py-2 text-sm bg-muted` div. The markdown elements inherit font sizing from the parent `text-sm`.

- **VALIDATE**: `cd frontend-admin && npx tsc --noEmit` (type-check passes)

### Task 6: VERIFY full build

- **IMPLEMENT**: Run type-check and build to ensure zero errors

- **COMMANDS**:
  ```bash
  cd frontend-admin && npx tsc --noEmit
  cd frontend-admin && npm run build
  ```

- **VALIDATE**: Exit code 0 for both commands. `frontend-admin/dist/` directory created.

---

## TESTING STRATEGY

### Unit Tests

- **Backend**: No specific unit test for `query_rag()` exists. Run existing test suite to ensure no regressions:
  ```bash
  cd backend && python -m pytest tests/ -x -q
  ```
  The existing tests test API endpoints with `TestClient` — they don't hit the RAG pipeline directly (it requires Qdrant + Ollama), so no testing impact.

- **Frontend**: No frontend tests exist in the project (no test runner configured). Validation relies on TypeScript compilation and manual testing.

### Integration Tests

- Backend integration tests require running services (Qdrant, Ollama, PostgreSQL). The existing test suite uses mocked env vars and doesn't test `query_rag` directly.
- Frontend integration testing is manual (see Manual Validation below).

### Edge Cases

| Scenario | Expected Behavior |
|---|---|
| Source doc has `type: "image"` but no `doc_id` in metadata | Source rendered without `image_preview` — no crash |
| Docstore `mget` returns `None` for a valid `doc_id` | Source rendered without `image_preview` — graceful degradation |
| Image base64 string is malformed | Browser shows broken image icon, no crash |
| Image base64 is stored as `bytes` in docstore | Safe `isinstance` check decodes to string |
| No image sources returned (all text/table) | No `<details>` elements rendered, no visual change |
| LLM returns markdown with tables/code/headings | Rendered with styled components |
| Assistant message is empty string | ReactMarkdown renders nothing — bubble appears empty |
| User message contains markdown-like characters | Rendered as plain text — no markdown processing |
| Very large base64 string | Collapsed by default in `<details>`, `max-h-64` constrains rendered size |

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Backend Syntax

```bash
cd backend && python -c "from app.rag.pipeline import query_rag; print('pipeline.py import OK')"
```

### Level 2: Backend Tests

```bash
cd backend && python -m pytest tests/ -x -q
```

### Level 3: Frontend TypeScript Compilation

```bash
cd frontend-admin && npx tsc --noEmit
```

### Level 4: Frontend Production Build

```bash
cd frontend-admin && npm run build
```

### Level 5: Frontend Lint

```bash
cd frontend-admin && npm run lint
```

### Level 6: Manual Validation

1. Start all services: `docker compose up -d qdrant postgres ollama` and `uv run uvicorn app.main:app` in `backend/`
2. Start frontend: `npm run dev` in `frontend-admin/`
3. Upload a PDF with images (e.g., a slide deck or research paper) via the Documents page
4. Wait for processing to complete (status = "ready")
5. Navigate to Chat page
6. Send a query about the uploaded document that should include content from image slides
7. Verify: Sources panel shows image sources with a "Show image" expandable section
8. Click "Show image" — verify the image renders correctly
9. Send a query that triggers a markdown response (e.g., "list the key points as a table")
10. Verify: Tables render with borders and proper alignment, code blocks have styled backgrounds, headings are bold and sized correctly
11. Verify: User messages remain as plain text (no markdown processing)

---

## ACCEPTANCE CRITERIA

- [ ] Backend `query_rag()` returns `image_preview` in source dicts for image-type sources
- [ ] Sources without `doc_id` metadata don't crash — rendered without image preview
- [ ] Frontend `SourceType` includes `image_preview?: string`
- [ ] Frontend TypeScript compilation passes with zero errors
- [ ] Frontend production build succeeds
- [ ] SourcePanel shows collapsible `<details>/<summary>` for image sources
- [ ] Clicking "Show image" displays the base64 image
- [ ] `react-markdown` and `remark-gfm` are installed as dependencies
- [ ] Assistant chat messages render markdown (bold, headings, code blocks, tables, links, lists, blockquotes)
- [ ] User chat messages remain as plain text
- [ ] Tables render with proper grid styling (borders, header backgrounds)
- [ ] Code blocks render with styled background and monospace font
- [ ] Existing backend tests pass
- [ ] No regressions in existing chat functionality (messages still appear, sources still show, form still submits)

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order (1 → 6)
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Backend syntax check passes (`python -c "from app.rag.pipeline import query_rag"`)
- [ ] Backend tests pass (`pytest tests/ -x -q`)
- [ ] Frontend TypeScript compilation passes (`npx tsc --noEmit`)
- [ ] Frontend production build passes (`npm run build`)
- [ ] Frontend lint passes (`npm run lint`)
- [ ] Manual testing confirms image previews and markdown rendering work
- [ ] Acceptance criteria all met

---

## NOTES

- The `image_preview` field is added to the source dict dynamically at runtime. The `ChatResponse` Pydantic model uses `List[Dict[str, Any]]` for sources, so no Pydantic model changes are needed on the backend.
- The `retriever.invoke(q)` call inside the chain (pipeline.py:84) already fetches originals from docstore for the LLM prompt. The docstore fetch we add in Task 1 is an additional, independent fetch — it does NOT replace or interfere with the chain.
- Base64 image data can be large (~100KB+ per image). Using `<details>` keeps the UI clean by collapsing images by default. The `max-h-64` CSS class prevents excessively tall images from breaking layout when expanded.
- `react-markdown@10` is an ESM-only package. Vite handles ESM natively, so no config changes needed.
- The project uses `verbatimModuleSyntax: true` in `tsconfig.app.json`. This means you must use `import type { ... }` for type-only imports and cannot use `import { ... }` for values that are only types. `react-markdown` and `remark-gfm` are runtime imports (not type-only), so `import ReactMarkdown from "react-markdown"` and `import remarkGfm from "remark-gfm"` are correct — they are values, not types.
