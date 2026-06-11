# Feature: Phase 2 — Frontend-Admin (Vite + React + shadcn/ui)

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

## Feature Description

Build the admin frontend SPA for Quaestio's enterprise RAG system. The app provides login authentication, a dashboard with system statistics, document management (upload, list, delete, reprocess), and a chat preview interface with source attribution. The architecture uses a **feature-based folder structure** (`features/<name>/`) with each feature owning its schemas, components, and API logic. Pages orchestrate features. Forms use **shadcn/ui Field + Controller pattern with react-hook-form + zod**.

## User Story

As an **admin user**,  
I want to **log in, manage documents, view system stats, and preview chat responses with source attribution**,  
So that **I can maintain the knowledge base and verify answer quality without needing technical tools**.

## Problem Statement

- The backend API exists (Phase 1) but has no frontend to interact with
- No frontend code exists on disk (`frontend-admin/` directory is absent)
- The admin needs a web UI for login, document management, dashboard monitoring, and chat preview

## Solution Statement

Build a Vite + React + TypeScript SPA with:
- Feature-based folder structure (auth, dashboard, documents, chat as feature modules)
- Pages layer that orchestrates features (LoginPage, DashboardPage, DocumentsPage, ChatPage)
- Shared API client with JWT interceptor (`lib/api-client.ts`)
- Auth context for token management (`context/AuthContext.tsx`)
- Centralized router with protected routes (`router.tsx`)
- shadcn/ui components with react-hook-form + zod for form validation
- React Query (TanStack Query v5) for server state management

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: `frontend-admin/` (entire new directory)
**Dependencies**: react 18, react-dom 18, react-router-dom 6, axios, @tanstack/react-query 5, react-hook-form 7, @hookform/resolvers, zod 3, tailwindcss 3.4, shadcn/ui, vite 5, typescript 5

---

## CONTEXT REFERENCES

### Relevant Codebase Files — YOU MUST READ THESE BEFORE IMPLEMENTING!

- `backend/app/api/auth.py` (lines 1-27) — **Why**: API contract for `POST /api/auth/login` — returns `{ access_token, token_type, expires_in }`
- `backend/app/api/documents.py` (lines 1-184) — **Why**: API contract for document CRUD — upload (multipart), list (paginated), delete, reprocess
- `backend/app/api/chat.py` (lines 1-40) — **Why**: API contract for `POST /api/chat` (public) and `POST /api/admin/chat` (with sources)
- `backend/app/api/admin.py` (lines 1-31) — **Why**: API contract for `GET /api/admin/stats` — returns doc counts, chunk count
- `PRD.md` (lines 252-295) — **Why**: Directory structure spec for frontend-admin/
- `PRD.md` (lines 800-830) — **Why**: Phase 2 deliverables and validation criteria

### New Files to Create

**Scaffold (created via shadcn CLI + manual edits):**
- `frontend-admin/package.json` — Dependencies
- `frontend-admin/vite.config.ts` — Vite config with `@` alias
- `frontend-admin/tsconfig.json` — TypeScript config with path aliases
- `frontend-admin/tsconfig.app.json` — App-specific TS config
- `frontend-admin/tsconfig.node.json` — Node-specific TS config
- `frontend-admin/tailwind.config.ts` — Tailwind CSS config
- `frontend-admin/postcss.config.js` — PostCSS config (if needed by Tailwind v3)
- `frontend-admin/index.html` — HTML entry point
- `frontend-admin/components.json` — shadcn/ui config
- `frontend-admin/src/index.css` — Tailwind imports + global styles
- `frontend-admin/src/main.tsx` — React DOM render entry

**shadcn/ui components (added via CLI):**
- `frontend-admin/src/components/ui/button.tsx`
- `frontend-admin/src/components/ui/card.tsx`
- `frontend-admin/src/components/ui/input.tsx`
- `frontend-admin/src/components/ui/input-group.tsx`
- `frontend-admin/src/components/ui/field.tsx`
- `frontend-admin/src/components/ui/badge.tsx`
- `frontend-admin/src/components/ui/table.tsx`
- `frontend-admin/src/components/ui/dialog.tsx`
- `frontend-admin/src/components/ui/textarea.tsx`
- `frontend-admin/src/components/ui/skeleton.tsx`

**Shared infrastructure:**
- `frontend-admin/src/lib/api-client.ts` — Axios instance + JWT interceptor
- `frontend-admin/src/context/AuthContext.tsx` — Auth state + token management
- `frontend-admin/src/hooks/useAuth.ts` — Convenience hook for auth context
- `frontend-admin/src/components/Layout.tsx` — App shell (sidebar/header)
- `frontend-admin/src/components/ProtectedRoute.tsx` — Auth guard

**Feature: auth:**
- `frontend-admin/src/features/auth/schema/login.ts` — Zod schema + type for login form
- `frontend-admin/src/features/auth/api/auth.ts` — `POST /api/auth/login` call
- `frontend-admin/src/features/auth/components/LoginForm.tsx` — shadcn form with react-hook-form

**Feature: dashboard:**
- `frontend-admin/src/features/dashboard/schema/stats.ts` — Stats response types
- `frontend-admin/src/features/dashboard/api/dashboard.ts` — `GET /api/admin/stats` call
- `frontend-admin/src/features/dashboard/components/StatsCard.tsx` — Single stat card
- `frontend-admin/src/features/dashboard/components/StatsGrid.tsx` — Grid of stat cards

**Feature: documents:**
- `frontend-admin/src/features/documents/schema/document.ts` — Document types + upload schema
- `frontend-admin/src/features/documents/api/documents.ts` — Document CRUD API calls
- `frontend-admin/src/features/documents/components/UploadZone.tsx` — Drag-drop upload form
- `frontend-admin/src/features/documents/components/DocumentTable.tsx` — Table with status/actions
- `frontend-admin/src/features/documents/components/DocumentActions.tsx` — Delete/Reprocess buttons

**Feature: chat:**
- `frontend-admin/src/features/chat/schema/chat.ts` — Chat request/response types
- `frontend-admin/src/features/chat/api/chat.ts` — `POST /api/chat` + `/api/admin/chat`
- `frontend-admin/src/features/chat/components/ChatForm.tsx` — Message input form
- `frontend-admin/src/features/chat/components/MessageList.tsx` — Chat bubbles
- `frontend-admin/src/features/chat/components/SourcePanel.tsx` — Source attribution panel

**Pages:**
- `frontend-admin/src/pages/LoginPage.tsx`
- `frontend-admin/src/pages/DashboardPage.tsx`
- `frontend-admin/src/pages/DocumentsPage.tsx`
- `frontend-admin/src/pages/ChatPage.tsx`

**Routes + App:**
- `frontend-admin/src/router.tsx` — Central route definitions
- `frontend-admin/src/App.tsx` — App wrapper with providers

### Relevant Documentation — YOU MUST READ THESE BEFORE IMPLEMENTING!

- [shadcn/ui Vite Installation](https://ui.shadcn.com/docs/installation/vite)
  - Specific section: "Existing Project" — manual setup with Tailwind v4 and `@tailwindcss/vite`
  - Why: Required for setting up project scaffold with shadcn/ui integration
- [shadcn/ui React Hook Form Guide](https://ui.shadcn.com/docs/forms/react-hook-form)
  - Specific section: Full form example with `Controller`, `Field`, `zodResolver`
  - Why: Required pattern for all forms (LoginForm, UploadZone, ChatForm)
- [TanStack Query v5 Quick Start](https://tanstack.com/query/latest/docs/framework/react/quick-start)
  - Specific section: `QueryClientProvider` setup + `useQuery` / `useMutation` hooks
  - Why: Used for server state fetching and caching
- [React Router v6 Tutorial](https://reactrouter.com/en/main/start/tutorial)
  - Specific section: `createBrowserRouter` + `RouterProvider`
  - Why: Pattern for central `router.tsx` with protected routes

### Patterns to Follow

**shadcn Form Pattern (from shadcn docs — React Hook Form guide):**
```tsx
import { zodResolver } from "@hookform/resolvers/zod"
import { Controller, useForm } from "react-hook-form"
import * as z from "zod"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldLabel } from "@/components/ui/field"
import { Input } from "@/components/ui/input"

const formSchema = z.object({
  email: z.string().email("Enter a valid email."),
})

export function LoginForm() {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: { email: "" },
  })

  function onSubmit(data: z.infer<typeof formSchema>) {
    // handle submit
  }

  return (
    <form onSubmit={form.handleSubmit(onSubmit)}>
      <Controller
        name="email"
        control={form.control}
        render={({ field, fieldState }) => (
          <Field data-invalid={fieldState.invalid}>
            <FieldLabel htmlFor={field.name}>Email</FieldLabel>
            <Input {...field} id={field.name} aria-invalid={fieldState.invalid} />
            {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
          </Field>
        )}
      />
      <Button type="submit">Submit</Button>
    </form>
  )
}
```

**Axios JWT Interceptor Pattern (from PRD spec):**
```tsx
import axios from "axios"

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  }
)

export default apiClient
```

**React Query Pattern (from TanStack Query docs):**
```tsx
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"

// Query
const { data, isLoading, error } = useQuery({
  queryKey: ["documents"],
  queryFn: () => apiClient.get("/api/documents/").then((r) => r.data),
})

// Mutation
const queryClient = useQueryClient()
const mutation = useMutation({
  mutationFn: (file: File) => {
    const formData = new FormData()
    formData.append("file", file)
    return apiClient.post("/api/documents/upload", formData)
  },
  onSuccess: () => {
    queryClient.invalidateQueries({ queryKey: ["documents"] })
  },
})
```

**Naming Conventions:**
- Files/folders: `kebab-case` for directories, `PascalCase` for component files, `camelCase` for utility files
- Components: `PascalCase` (e.g., `LoginForm`, `StatsCard`)
- Functions: `camelCase` (e.g., `loginUser`, `fetchDocuments`)
- Types/interfaces: `PascalCase` with `Type` suffix when needed (e.g., `LoginRequest`, `DocumentType`)
- Zod schemas: `camelCase` (e.g., `loginSchema`, `documentSchema`)
- API functions: `camelCase` (e.g., `loginApi`, `getDocumentsApi`)
- CSS classes: Tailwind utility classes only (no custom CSS files)

**Error Handling Pattern:**
- API errors: caught in react-query `onError` or component-level error boundaries
- Form errors: displayed via `<FieldError>` component from shadcn
- Toast notifications not required for MVP (errors shown inline)
- 401 responses: auto-redirect to login via Axios interceptor

---

## IMPLEMENTATION PLAN

### Phase 1: Project Scaffold (Vite + shadcn/ui Setup)

Setup Vite + React + TypeScript project, install dependencies, configure shadcn/ui, Tailwind, path aliases.

### Phase 2: Shared Infrastructure

Create Axios client with JWT interceptor, Auth context/provider, protected route wrapper, app layout, central router.

### Phase 3: Feature Implementation (auth, dashboard, documents, chat)

Build each feature's schema, API, and components. Build pages that orchestrate features.

### Phase 4: Integration & Polish

Wire up App.tsx with providers, validate the full app runs with `npm run dev`, verify lint passes.

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task 1: CREATE frontend-admin directory and initialize Vite project

- **IMPLEMENT**: Create `frontend-admin/` with Vite + React + TypeScript template using `npm create vite@latest`
- **PATTERN**: Standard Vite scaffold: `npm create vite@latest frontend-admin -- --template react-ts`
- **GOTCHA**: Run this from project root, NOT inside `backend/`. The `--template react-ts` flag generates a TypeScript React project.
- **VALIDATE**: `ls frontend-admin/package.json` and `ls frontend-admin/src/main.tsx`

### Task 2: INSTALL all dependencies

- **IMPLEMENT**: Install runtime deps + dev deps in `frontend-admin/`
- **COMMANDS**:
  ```bash
  cd frontend-admin
  npm install react-router-dom axios @tanstack/react-query
  npm install react-hook-form @hookform/resolvers zod
  npm install -D @types/node tailwindcss @tailwindcss/vite
  ```
- **VALIDATE**: `npm ls react-router-dom @tanstack/react-query react-hook-form zod`

### Task 3: CONFIGURE path aliases and Tailwind

- **IMPLEMENT**: Update `tsconfig.json`, `tsconfig.app.json`, and `vite.config.ts` to support `@/` alias pointing to `./src/` and add the Tailwind CSS Vite plugin
- **PATTERN**: Follow [shadcn Vite existing project guide](https://ui.shadcn.com/docs/installation/vite#existing-project)
- **tsconfig.json** — add `compilerOptions.baseUrl` and `compilerOptions.paths`
- **tsconfig.app.json** — add same `compilerOptions.baseUrl` and `paths`
- **vite.config.ts** — add `@tailwindcss/vite` to plugins and `resolve.alias` for `@`
- **src/index.css** — replace with `@import "tailwindcss";`
- **GOTCHA**: Vite splits TS config; must edit both `tsconfig.json` AND `tsconfig.app.json`
- **VALIDATE**: `npx tsc --noEmit` (should compile without errors)

### Task 4: INITIALIZE shadcn/ui

- **IMPLEMENT**: Run `npx shadcn@latest init` in `frontend-admin/` directory, choose default options (TypeScript, Tailwind CSS, `@/` alias)
- **PATTERN**: Follow [shadcn Vite installation](https://ui.shadcn.com/docs/installation/vite) "Existing Project" -> "Run the CLI"
- **GOTCHA**: The CLI will create `components.json` and `src/components/ui/` directory with sample components; answer prompts: TypeScript=Yes, style=default, baseColor=slate, CSS variables=Yes
- **VALIDATE**: `ls frontend-admin/components.json` and confirm `"style": "default"` and `"tailwind": { "config": "..." }`

### Task 5: ADD shadcn/ui components via CLI

- **IMPLEMENT**: Add required components: `button`, `card`, `input`, `badge`, `table`, `dialog`, `textarea`, `skeleton`
- **PATTERN**: `npx shadcn@latest add button` etc for each component
- **NOTE**: `field`, `input-group`, and related form primitives are part of the latest shadcn/ui v4. If not available as separate add-ons, they may be bundled with the form pattern. Check the actual CLI output. If `field` is not available as a standalone add, create it manually following the shadcn Field component source.
- **COMMANDS**:
  ```bash
  npx shadcn@latest add button card input badge table dialog textarea skeleton
  npx shadcn@latest add field input-group  # if available
  ```
- **VALIDATE**: `ls frontend-admin/src/components/ui/button.tsx` exists

### Task 6: CREATE `src/lib/api-client.ts`

- **IMPLEMENT**: Axios instance with `baseURL` from `import.meta.env.VITE_API_URL || "http://localhost:8000"`, request interceptor to attach `Authorization: Bearer <token>` from localStorage, response interceptor to redirect to `/login` on 401
- **PATTERN**: Axios interceptor pattern from PRD spec
- **IMPORTS**: `import axios from "axios"`
- **GOTCHA**: Use `import.meta.env.VITE_*` for Vite env vars; create `.env` file with `VITE_API_URL=http://localhost:8000`
- **VALIDATE**: `node -e "require('./src/lib/api-client.ts')"` (won't work in Node, verify with TypeScript compilation)

### Task 7: CREATE `src/context/AuthContext.tsx`

- **IMPLEMENT**: React context providing `{ token, isAuthenticated, login, logout }`. Token stored in localStorage. On mount, read token from localStorage.
- **PATTERN**: Standard React Context + useState pattern
- **IMPORTS**: `import { createContext, useContext, useState, ReactNode } from "react"`
- **GOTCHA**: Wrap children with `AuthProvider` in `App.tsx`; provide `login` function that stores token and calls `apiClient`; provide `logout` that removes from localStorage
- **VALIDATE**: `npx tsc --noEmit` (type-check passes)

### Task 8: CREATE `src/hooks/useAuth.ts`

- **IMPLEMENT**: Thin wrapper hook `export const useAuth = () => useContext(AuthContext)`
- **PATTERN**: Standard custom hook for consuming AuthContext
- **IMPORTS**: `import { useContext } from "react"; import { AuthContext } from "@/context/AuthContext"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 9: CREATE `src/components/ProtectedRoute.tsx`

- **IMPLEMENT**: Component that checks `isAuthenticated` from `useAuth()`. If not authenticated, redirect to `/login` using `<Navigate to="/login" replace />`. Otherwise render `<Outlet />`.
- **PATTERN**: React Router v6 layout route pattern
- **IMPORTS**: `import { Navigate, Outlet } from "react-router-dom"; import { useAuth } from "@/hooks/useAuth"`
- **GOTCHA**: Use `<Outlet />` for nested routes, not `children` prop
- **VALIDATE**: `npx tsc --noEmit`

### Task 10: CREATE `src/components/Layout.tsx`

- **IMPLEMENT**: App shell with sidebar navigation (links to Dashboard, Documents, Chat) and header with logout button. Renders `<Outlet />` for page content.
- **PATTERN**: React Router v6 layout route with `<Outlet />`
- **IMPORTS**: `import { Link, Outlet, useNavigate } from "react-router-dom"; import { useAuth } from "@/hooks/useAuth"; import { Button } from "@/components/ui/button"`
- **GOTCHA**: Sidebar should show app name "Quaestio", nav links with active state, logout at bottom
- **VALIDATE**: `npx tsc --noEmit`

### Task 11: CREATE `src/features/auth/schema/login.ts`

- **IMPLEMENT**: Zod schema `loginSchema` with `username: z.string().min(1, "Username is required")` and `password: z.string().min(1, "Password is required")`. Export `LoginFormValues` type via `z.infer`.
- **PATTERN**: shadcn form pattern
- **IMPORTS**: `import * as z from "zod"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 12: CREATE `src/features/auth/api/auth.ts`

- **IMPLEMENT**: `loginApi(username: string, password: string): Promise<{ access_token: string; token_type: string; expires_in: number }>` — POST to `/api/auth/login` with `OAuth2PasswordRequestForm` body (use `new URLSearchParams({ username, password })`)
- **PATTERN**: Axios POST with form-encoded body (matching FastAPI's `OAuth2PasswordRequestForm`)
- **IMPORTS**: `import apiClient from "@/lib/api-client"`
- **GOTCHA**: Backend expects `application/x-www-form-urlencoded` body, NOT JSON. Use `URLSearchParams`.
- **VALIDATE**: `npx tsc --noEmit`

### Task 13: CREATE `src/features/auth/components/LoginForm.tsx`

- **IMPLEMENT**: shadcn form with `Controller` + `Field` pattern. Two fields: `username` (Input) and `password` (Input type=password). On submit calls `loginApi`, stores token via `login()` from `useAuth()`. Shows inline error on failure. Button shows loading state during submission.
- **PATTERN**: shadcn docs React Hook Form guide — `<Controller name="..." control={form.control} render={({ field, fieldState }) => <Field data-invalid={fieldState.invalid}> <FieldLabel>...` 
- **IMPORTS**: `import { Controller, useForm } from "react-hook-form"; import { zodResolver } from "@hookform/resolvers/zod"; import * as z from "zod"; import { Button } from "@/components/ui/button"; import { Field, FieldError, FieldLabel, FieldGroup } from "@/components/ui/field"; import { Input } from "@/components/ui/input"; import { loginSchema, LoginFormValues } from "@/features/auth/schema/login"; import { loginApi } from "@/features/auth/api/auth"; import { useAuth } from "@/hooks/useAuth"`
- **GOTCHA**: Use `form.handleSubmit(onSubmit)` on `<form>` element; set `formState.isSubmitting` for button loading state
- **VALIDATE**: `npx tsc --noEmit`

### Task 14: CREATE `src/features/dashboard/schema/stats.ts`

- **IMPLEMENT**: TypeScript type/interface for `StatsResponse: { total_documents, ready_documents, failed_documents, processing_documents, total_chunks, total_queries }`. All fields are numbers.
- **VALIDATE**: `npx tsc --noEmit`

### Task 15: CREATE `src/features/dashboard/api/dashboard.ts`

- **IMPLEMENT**: `fetchStats(): Promise<StatsResponse>` — GET `/api/admin/stats` with auth header
- **PATTERN**: Axios GET via apiClient (auth header auto-attached by interceptor)
- **IMPORTS**: `import apiClient from "@/lib/api-client"; import { StatsResponse } from "@/features/dashboard/schema/stats"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 16: CREATE `src/features/dashboard/components/StatsCard.tsx`

- **IMPLEMENT**: Simple card component displaying a label (e.g., "Total Documents") and a value (number). Accepts `{ label: string; value: number | string; variant?: "default" | "success" | "error" | "warning" }` props.
- **PATTERN**: `<Card><CardHeader><CardTitle>{label}</CardTitle></CardHeader><CardContent><p className="text-3xl font-bold">{value}</p></CardContent></Card>`
- **IMPORTS**: `import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 17: CREATE `src/features/dashboard/components/StatsGrid.tsx`

- **IMPLEMENT**: Grid layout of `StatsCard` components. Uses `useQuery(["stats"], fetchStats)` from React Query. Shows loading skeleton while fetching, error state on failure.
- **PATTERN**: React Query `useQuery` + conditional rendering (loading/error/data states)
- **IMPORTS**: `import { useQuery } from "@tanstack/react-query"; import { fetchStats } from "@/features/dashboard/api/dashboard"; import { StatsCard } from "@/features/dashboard/components/StatsCard"; import { Skeleton } from "@/components/ui/skeleton"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 18: CREATE `src/features/documents/schema/document.ts`

- **IMPLEMENT**: Types for `DocumentType: { id, filename, status, chunk_count, created_at, metadata }` and `DocumentsListResponse: { total, skip, limit, documents: DocumentType[] }`. No zod schema needed (no form for documents list). 
- **VALIDATE**: `npx tsc --noEmit`

### Task 19: CREATE `src/features/documents/api/documents.ts`

- **IMPLEMENT**: API functions:
  - `getDocumentsApi(params?: { status?: string; skip?: number; limit?: number }): Promise<DocumentsListResponse>` — GET `/api/documents/`
  - `uploadDocumentApi(file: File): Promise<{ id: string; filename: string; status: string; message: string }>` — POST `/api/documents/upload` with FormData
  - `deleteDocumentApi(id: string): Promise<{ message: string }>` — DELETE `/api/documents/{id}`
  - `reprocessDocumentApi(id: string): Promise<{ id: string; filename: string; status: string; message: string }>` — POST `/api/documents/reprocess/{id}`
- **PATTERN**: Axios calls via apiClient; upload uses `multipart/form-data`
- **IMPORTS**: `import apiClient from "@/lib/api-client"; import { DocumentsListResponse, DocumentType } from "@/features/documents/schema/document"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 20: CREATE `src/features/documents/components/UploadZone.tsx`

- **IMPLEMENT**: shadcn form with react-hook-form for file upload. Single file input field with drag-and-drop support. Shows selected filename, file size validation (max 50MB — match backend), and allowed extensions (.pdf, .docx, .doc, .txt, .md). Uses `useMutation` from React Query to call `uploadDocumentApi`, invalidates documents query on success.
- **PATTERN**: `Controller` with `<Input type="file">` wrapped in `<Field>`. Use `useMutation` with `onSuccess: () => queryClient.invalidateQueries({ queryKey: ["documents"] })`
- **IMPORTS**: `import { Controller, useForm } from "react-hook-form"; import { zodResolver } from "@hookform/resolvers/zod"; import * as z from "zod"; import { useMutation, useQueryClient } from "@tanstack/react-query"; import { uploadDocumentApi } from "@/features/documents/api/documents"; import { Button } from "@/components/ui/button"; import { Field, FieldDescription, FieldError, FieldLabel } from "@/components/ui/field"; import { Input } from "@/components/ui/input"`
- **GOTCHA**: File input is uncontrolled; use `onChange` to capture `File` from `event.target.files[0]`. Zod schema: `z.instanceof(File)` or custom refinement. Alternatively, just use `useState` for the file and react-hook-form for validation.
- **VALIDATE**: `npx tsc --noEmit`

### Task 21: CREATE `src/features/documents/components/DocumentTable.tsx`

- **IMPLEMENT**: Table component showing documents with columns: Filename, Status (badge: green=ready, red=failed, yellow=processing), Chunk Count, Created At, Actions (delete/reprocess). Uses `useQuery(["documents"], getDocumentsApi)` for data. Shows loading skeleton, empty state, error state.
- **PATTERN**: `<Table>` from shadcn/ui with `<TableHeader>`, `<TableBody>`, etc. Map over data rows.
- **IMPORTS**: `import { useQuery } from "@tanstack/react-query"; import { getDocumentsApi } from "@/features/documents/api/documents"; import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"; import { Badge } from "@/components/ui/badge"; import { Skeleton } from "@/components/ui/skeleton"; import { DocumentActions } from "@/features/documents/components/DocumentActions"`
- **GOTCHA**: Format `created_at` as readable date; map status to badge color variant
- **VALIDATE**: `npx tsc --noEmit`

### Task 22: CREATE `src/features/documents/components/DocumentActions.tsx`

- **IMPLEMENT**: Component with Delete and Reprocess buttons. Delete shows confirmation dialog (shadcn Dialog) before proceeding. Uses `useMutation` for both actions, invalidates document list on success.
- **PATTERN**: shadcn `<Dialog>` for delete confirmation; separate mutation for delete and reprocess
- **IMPORTS**: `import { useMutation, useQueryClient } from "@tanstack/react-query"; import { Button } from "@/components/ui/button"; import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"; import { deleteDocumentApi, reprocessDocumentApi } from "@/features/documents/api/documents"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 23: CREATE `src/features/chat/schema/chat.ts`

- **IMPLEMENT**: Types for `ChatRequest: { query: string; session_id?: string }`, `ChatResponse: { response: string; session_id?: string; sources?: SourceType[] }`, `SourceType: { content_preview: string; type: string; document: string; score: number }`
- **VALIDATE**: `npx tsc --noEmit`

### Task 24: CREATE `src/features/chat/api/chat.ts`

- **IMPLEMENT**: `sendChatApi(query: string, sessionId?: string): Promise<ChatResponse>` — POST `/api/chat` (public, no auth). `sendAdminChatApi(query: string, sessionId?: string): Promise<ChatResponse>` — POST `/api/admin/chat` (auth required, header auto-attached).
- **PATTERN**: Axios POST with JSON body `{ query, session_id }`
- **IMPORTS**: `import apiClient from "@/lib/api-client"; import { ChatRequest, ChatResponse } from "@/features/chat/schema/chat"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 25: CREATE `src/features/chat/components/ChatForm.tsx`

- **IMPLEMENT**: shadcn form with react-hook-form. Single textarea input for the query. Submit button. Uses `useMutation` to call `sendAdminChatApi`. Clears form on success.
- **PATTERN**: `Controller` with `<Textarea>` in `<Field>`. `useMutation` with `onSuccess`.
- **IMPORTS**: `import { Controller, useForm } from "react-hook-form"; import { useMutation } from "@tanstack/react-query"; import { sendAdminChatApi } from "@/features/chat/api/chat"; import { Button } from "@/components/ui/button"; import { Field, FieldError, FieldLabel } from "@/components/ui/field"; import { Textarea } from "@/components/ui/textarea"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 26: CREATE `src/features/chat/components/MessageList.tsx`

- **IMPLEMENT**: Displays a list of chat messages (user query + bot response). Accepts `messages: Array<{ role: "user" | "assistant"; content: string }>` prop. User messages right-aligned, assistant messages left-aligned with styling differences.
- **PATTERN**: Simple `.map()` rendering; user messages with blue background, assistant with gray
- **VALIDATE**: `npx tsc --noEmit`

### Task 27: CREATE `src/features/chat/components/SourcePanel.tsx`

- **IMPLEMENT**: Sidebar/panel showing retrieved source chunks for the last admin chat response. Accepts `sources: SourceType[]` prop. Each source shows document name, content preview (truncated to 200 chars), type badge, relevance score.
- **PATTERN**: Card for each source; map sources array
- **IMPORTS**: `import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"; import { Badge } from "@/components/ui/badge"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 28: CREATE `src/pages/LoginPage.tsx`

- **IMPLEMENT**: Full-screen centered login page. Contains `<LoginForm />`. If user is already authenticated (`useAuth().isAuthenticated`), redirect to `/dashboard`. Shows app name/logo above the form.
- **PATTERN**: `useAuth().isAuthenticated` → `<Navigate to="/dashboard" replace />`
- **IMPORTS**: `import { Navigate } from "react-router-dom"; import { useAuth } from "@/hooks/useAuth"; import { LoginForm } from "@/features/auth/components/LoginForm"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 29: CREATE `src/pages/DashboardPage.tsx`

- **IMPLEMENT**: Page that renders `<StatsGrid />`. Title "Dashboard" at top.
- **PATTERN**: Simple page component wrapping feature component
- **IMPORTS**: `import { StatsGrid } from "@/features/dashboard/components/StatsGrid"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 30: CREATE `src/pages/DocumentsPage.tsx`

- **IMPLEMENT**: Page that renders `<UploadZone />` at top and `<DocumentTable />` below. Title "Documents" at top.
- **PATTERN**: Page orchestration — combine upload + list
- **IMPORTS**: `import { UploadZone } from "@/features/documents/components/UploadZone"; import { DocumentTable } from "@/features/documents/components/DocumentTable"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 31: CREATE `src/pages/ChatPage.tsx`

- **IMPLEMENT**: Page with chat interface. Left side: `<MessageList />` + `<ChatForm />`. Right side: `<SourcePanel />` (collapsible on mobile). Manages message state and session_id locally. On each response, appends user message and bot message to list, updates sources.
- **PATTERN**: `useState` for messages array and sources; `useMutation` for send; `useRef` for auto-scroll
- **IMPORTS**: `import { useState } from "react"; import { useMutation } from "@tanstack/react-query"; import { sendAdminChatApi } from "@/features/chat/api/chat"; import { ChatForm } from "@/features/chat/components/ChatForm"; import { MessageList } from "@/features/chat/components/MessageList"; import { SourcePanel } from "@/features/chat/components/SourcePanel"`
- **GOTCHA**: Generate `session_id` (crypto.randomUUID()) on first message; track messages as `Array<{role, content}>`
- **VALIDATE**: `npx tsc --noEmit`

### Task 32: CREATE `src/router.tsx`

- **IMPLEMENT**: Centralized route definitions using `createBrowserRouter`:
  - `/login` — `<LoginPage />`
  - `/` — `<ProtectedRoute />` layout → `<Layout />` with nested routes:
    - `dashboard` — `<DashboardPage />`
    - `documents` — `<DocumentsPage />`
    - `chat` — `<ChatPage />`
  - `*` — redirect to `/dashboard`
- **PATTERN**: React Router v6 `createBrowserRouter` with layout routes
- **IMPORTS**: `import { createBrowserRouter, Navigate } from "react-router-dom"; import { ProtectedRoute } from "@/components/ProtectedRoute"; import { Layout } from "@/components/Layout"; import { LoginPage } from "@/pages/LoginPage"; import { DashboardPage } from "@/pages/DashboardPage"; import { DocumentsPage } from "@/pages/DocumentsPage"; import { ChatPage } from "@/pages/ChatPage"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 33: CREATE `src/App.tsx`

- **IMPLEMENT**: Root component that wraps `<RouterProvider>` with `<AuthProvider>` and `<QueryClientProvider>`.
- **PATTERN**: Provider hierarchy: `QueryClientProvider > AuthProvider > RouterProvider`
- **IMPORTS**: `import { QueryClient, QueryClientProvider } from "@tanstack/react-query"; import { RouterProvider } from "react-router-dom"; import { AuthProvider } from "@/context/AuthContext"; import { router } from "@/router"`
- **VALIDATE**: `npx tsc --noEmit`

### Task 34: UPDATE `src/main.tsx`

- **IMPLEMENT**: Replace Vite default with `import { App } from "@/App"` and `createRoot(document.getElementById("root")!).render(<App />)`
- **PATTERN**: Standard Vite React entry point
- **VALIDATE**: `npx tsc --noEmit`

### Task 35: CREATE `.env` file

- **IMPLEMENT**: Create `frontend-admin/.env` with `VITE_API_URL=http://localhost:8000`
- **GOTCHA**: Vite env vars must be prefixed with `VITE_`
- **VALIDATE**: `cat frontend-admin/.env`

### Task 36: VERIFY full build

- **IMPLEMENT**: Run `npm run build` in `frontend-admin/` to ensure zero TypeScript errors and successful production build
- **COMMAND**: `cd frontend-admin && npm run build`
- **VALIDATE**: Exit code 0, `dist/` directory created

---

## TESTING STRATEGY

### Unit Tests

Not required for MVP Phase 2. The focus is on getting a working UI. Tests can be added in Phase 4.

### Edge Cases

- Login form: empty fields, wrong credentials (show error), already authenticated (redirect)
- Documents: empty list (show "No documents" message), 50MB+ file (reject client-side), unsupported extension
- Chat: empty query (disable submit), Ollama offline (show API error), no sources (hide source panel)
- Auth: expired token (interceptor redirects to /login), direct URL access without token (redirect)
- Upload: file type validation client-side before sending to backend

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: TypeScript Compilation

```bash
cd frontend-admin && npx tsc --noEmit
```

### Level 2: Production Build

```bash
cd frontend-admin && npm run build
```

### Level 3: Dev Server Start

```bash
cd frontend-admin && npm run dev
```
Visit `http://localhost:5173` — app should load and redirect to `/login` (no token).

### Level 4: Manual Validation

1. Visit `http://localhost:5173` → redirected to `/login`
2. Submit wrong credentials → error message shown
3. Submit correct credentials → redirected to `/dashboard` with stats loading
4. Navigate to Documents → upload a PDF → see it appear in table
5. Navigate to Chat → send a query → see response + sources
6. Refresh page → still authenticated (token in localStorage)
7. Click Logout → redirected to `/login`

---

## ACCEPTANCE CRITERIA

- [ ] Vite dev server starts without errors
- [ ] TypeScript compilation passes with zero errors
- [ ] Production build succeeds (`npm run build` creates `dist/`)
- [ ] Login form renders with username + password fields and submit button
- [ ] Login with valid credentials stores JWT and redirects to dashboard
- [ ] Login with invalid credentials shows inline error
- [ ] Dashboard page shows stats cards (loading skeleton then data or error)
- [ ] Documents page shows upload zone + document table
- [ ] Document upload via drag-and-drop shows file in table after processing
- [ ] Document delete shows confirmation dialog and removes document
- [ ] Document reprocess resets document to processing state
- [ ] Chat page shows message list + input form + source panel
- [ ] Chat submit sends query and displays response + sources
- [ ] Unauthenticated access to any route redirects to `/login`
- [ ] Logout clears token and redirects to `/login`
- [ ] Page refresh preserves auth state (token in localStorage)
- [ ] All axios requests include `Authorization: Bearer <token>` header when authenticated
- [ ] 401 responses trigger automatic redirect to `/login`

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] TypeScript compilation passes (`npx tsc --noEmit`)
- [ ] Production build passes (`npm run build`)
- [ ] Manual testing confirms feature works
- [ ] Acceptance criteria all met

---

## NOTES

- The `field` and `input-group` shadcn components may be bundled differently in shadcn/ui v4; if the CLI doesn't provide them, create manually following the [shadcn Field component source](https://ui.shadcn.com/docs/components/field). The latest shadcn/ui uses a `<Field>` primitive that wraps `<Label>`, `<p>` for description/error.
- TanStack Query v5 uses string query keys (not tuple by default), but tuple patterns are also supported.
- The backend API at `POST /api/auth/login` expects `application/x-www-form-urlencoded` (not JSON). Use `new URLSearchParams({ username, password })` for the request body.
- File upload endpoint expects `multipart/form-data` with field name `file`.
- All admin API endpoints require `Authorization: Bearer <token>` header (handled automatically by Axios interceptor).
- The `chunk_count` field from backend is a string (`str`) in the Document model — keep as string when displaying.
- `created_at` is an ISO datetime string — format with `new Date(d.created_at).toLocaleDateString()`.
