# Feature: Phase 2 — Frontend-Admin (Vite + React)

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

---

## Feature Description

Build the admin frontend dashboard for Quaestio — a single-page application (SPA) that enables company administrators to log in, upload and manage documents, view system statistics, and test the RAG chat interface with source attribution.

This is a pure frontend project at `frontend-admin/` that communicates exclusively with the existing Phase 1 backend API at `http://localhost:8000`.

---

## User Story

As a **company knowledge manager (admin)**,
I want to **upload documents, monitor their ingestion status, view system statistics, and test the chat interface with source attribution**,
So that **I can manage the knowledge base and verify answer quality before employees use the system**.

---

## Problem Statement

The Phase 1 backend exposes a complete REST API (auth, document CRUD, chat, admin stats), but there is no user interface. Admins must use `curl` or Swagger UI to interact with the system. Without a frontend, the system cannot be used by non-technical administrators.

---

## Solution Statement

Build a Vite + React + TypeScript SPA under `frontend-admin/` with:

1. **Login page** — username/password form, JWT stored in localStorage
2. **Dashboard page** — stats cards (doc counts, chunk count) fetched from `/api/admin/stats`
3. **Documents page** — drag-and-drop upload zone, paginated table with status badges, delete/reprocess actions
4. **Chat page** — message history, input field, togglable source attribution panel
5. **Axios client** with JWT interceptor — auto-attaches Bearer token, redirects to login on 401
6. **Protected routes** via React Router — redirect to `/login` if no token

---

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: High
**Primary Systems Affected**: `frontend-admin/` (new directory)
**Dependencies**: React 19, Vite 6, TypeScript 5, React Router 7, Axios, Tailwind CSS v4, shadcn/ui, TanStack React Query v5, Vitest, React Testing Library

---

## CONTEXT REFERENCES

### Relevant Codebase Files — YOU MUST READ THESE BEFORE IMPLEMENTING!

- `backend/app/api/auth.py:9-27` — **Why**: Login endpoint shape (form_data, response shape `{access_token, token_type, expires_in}`)
- `backend/app/api/documents.py:62-184` — **Why**: All document endpoints with exact request/response shapes (upload, list, delete, reprocess)
- `backend/app/api/chat.py:20-40` — **Why**: Chat endpoints request/response (`{query, session_id}`, `{response, session_id, sources}`)
- `backend/app/api/admin.py:9-31` — **Why**: Stats endpoint response shape (`{total_documents, ready_documents, failed_documents, processing_documents, total_chunks, total_queries}`)
- `backend/app/core/config.py:6-40` — **Why**: CORS `ALLOWED_ORIGINS` setting (currently `http://localhost:3000`)
- `backend/app/main.py:24-31` — **Why**: CORS middleware config (allowed origins, methods, headers)
- `docker-compose.yml:1-65` — **Why**: Existing Docker Compose; we will add frontend-admin service
- `PRD.md:380-391` — **Why**: Frontend tech stack spec (React ^18, Vite ^5, React Router ^6, Axios, Tailwind CSS ^3.4, shadcn/ui, React Query ^5)
- `PRD.md:776-798` — **Why**: Phase 2 deliverables and validation criteria
- `PRD.md:825-850` — **Why**: Docker Compose integration (Phase 3 mentions frontend Dockerfile)
- `.gitignore:1-16` — **Why**: Must ensure `frontend-admin/node_modules` and `frontend-admin/.env` are ignored

### New Files to Create (under `frontend-admin/`)

```
frontend-admin/
├── public/
│   └── favicon.svg
├── src/
│   ├── api/
│   │   ├── client.ts              # Axios instance + JWT interceptor
│   │   ├── auth.ts                # login() function
│   │   ├── documents.ts           # list, upload, delete, reprocess
│   │   └── chat.ts                # sendChatMessage()
│   ├── components/
│   │   └── ui/                    # shadcn/ui auto-generated components
│   ├── hooks/
│   │   ├── useAuth.ts             # Auth state context + hook
│   │   └── useDocuments.ts        # React Query hooks for documents
│   ├── lib/
│   │   └── utils.ts               # cn() utility from shadcn/ui
│   ├── pages/
│   │   ├── Login.tsx              # Login form page
│   │   ├── Dashboard.tsx          # Stats cards page
│   │   ├── Documents.tsx          # Upload + document table page
│   │   └── Chat.tsx               # Chat interface page
│   ├── App.tsx                    # Router + QueryClientProvider + AuthProvider
│   ├── main.tsx                   # ReactDOM.createRoot entry
│   └── index.css                  # Tailwind import + shadcn CSS vars
├── index.html
├── package.json
├── tsconfig.json
├── tsconfig.app.json
├── tsconfig.node.json
├── vite.config.ts
├── components.json                # shadcn/ui config
└── Dockerfile                     # Multi-stage build (Node build → Nginx serve)
```

### Relevant Documentation — YOU SHOULD READ THESE BEFORE IMPLEMENTING!

- [shadcn/ui Vite Installation](https://ui.shadcn.com/docs/installation/vite)
  - Specific section: Full setup for Vite + Tailwind v4
  - Why: Required to scaffold shadcn/ui with Tailwind v4 + `@tailwindcss/vite` plugin
- [TanStack React Query v5 Docs](https://tanstack.com/query/latest/docs/framework/react/overview)
  - Specific section: `useQuery` and `useMutation` hooks
  - Why: Data fetching pattern for API calls with caching
- [React Router v7 Docs](https://reactrouter.com/start/library/installation)
  - Specific section: `createBrowserRouter` and `<RouterProvider>`
  - Why: Routing with protected routes pattern
- [Axios Interceptors](https://axios-http.com/docs/interceptors)
  - Specific section: Request interceptor for JWT, Response interceptor for 401 redirect
  - Why: Required for `client.ts`
- [shadcn/ui Components Library](https://ui.shadcn.com/docs/components)
  - Specific section: button, card, input, badge, table, dialog, toast/sonner
  - Why: UI components to use across all pages
- [Tailwind CSS v4 Docs](https://tailwindcss.com/docs/installation/vite)
  - Specific section: Vite plugin setup (`@tailwindcss/vite`)
  - Why: New v4 uses `@import "tailwindcss"` instead of `@tailwind` directives

### Patterns to Follow

**Naming Conventions:**
- Files: `PascalCase.tsx` for components/pages, `camelCase.ts` for utilities/hooks/api
- Functions: `camelCase` for hooks and utilities, `PascalCase` for components
- API modules: grouped by domain (`auth.ts`, `documents.ts`, `chat.ts`)
- Exports: Named exports for everything (no default exports)
- CSS: Tailwind utility classes only, no custom CSS files (except `index.css` for Tailwind + CSS vars)

**Error Handling:**
- API errors caught by Axios interceptor → show toast notification via `sonner` (shadcn/ui toast)
- 401 responses → clear localStorage token → redirect to `/login`
- Form validation → client-side before API call, show error messages inline
- React Query `onError` callbacks for data fetching errors

**Component Pattern:**
```tsx
// pages/Login.tsx
export function Login() {
  // hooks at top
  // handlers in middle
  // JSX at bottom
}
```

**Axios Client Pattern (MIRROR from `backend/app/api/*` structure):**
```typescript
// src/api/client.ts
import axios from 'axios';

const apiClient = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: { 'Content-Type': 'application/json' },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

**React Query Hook Pattern:**
```typescript
// hooks/useDocuments.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { listDocuments, deleteDocument } from '@/api/documents';

export function useDocuments(status?: string) {
  return useQuery({
    queryKey: ['documents', status],
    queryFn: () => listDocuments(status),
  });
}
```

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation (Project Scaffold, Config, Dependencies)

Set up the Vite project, install dependencies, configure build tools.

#### Tasks:

**CREATE `frontend-admin/` directory structure**

- **IMPLEMENT**: Scaffold a Vite 6 + React + TypeScript project
- **PATTERN**: Use `npm create vite@latest frontend-admin -- --template react-ts` OR manually create files
- **GOTCHA**: The PRD specifies Vite ^5, but we are in 2026 — use Vite 6 (latest stable); React 19 is the current stable version
- **VALIDATE**: `ls frontend-admin/src/` shows `main.tsx`, `App.tsx`

**CREATE `frontend-admin/package.json`**

- **IMPLEMENT**: All production and dev dependencies
- **PATTERN**: Group by category
- **IMPORTS**:
  - **Dependencies**: `react`, `react-dom`, `react-router`, `axios`, `@tanstack/react-query`, `sonner`, `lucide-react`, `clsx`, `tailwind-merge`, `class-variance-authority`, `@radix-ui/react-dialog`, `@radix-ui/react-dropdown-menu`, `@radix-ui/react-toast`
  - **Dev Dependencies**: `typescript`, `@types/react`, `@types/react-dom`, `vite`, `@vitejs/plugin-react`, `@tailwindcss/vite`, `tailwindcss`, `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom`, `@types/node`
- **GOTCHA**: `react-router` v7 uses library mode for SPAs (not framework mode); `@tailwindcss/vite` is the Tailwind v4 Vite plugin (not `tailwindcss` + PostCSS); `sonner` is shadcn/ui's recommended toast library
- **VALIDATE**: `cd frontend-admin && npm install` exits with code 0

```json
{
  "name": "quaestio-frontend-admin",
  "private": true,
  "version": "0.1.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "tsc -b && vite build",
    "preview": "vite preview",
    "test": "vitest",
    "test:run": "vitest run"
  },
  "dependencies": {
    "react": "^19.0.0",
    "react-dom": "^19.0.0",
    "react-router": "^7.0.0",
    "axios": "^1.7.0",
    "@tanstack/react-query": "^5.60.0",
    "@tanstack/react-query-devtools": "^5.60.0",
    "sonner": "^1.7.0",
    "lucide-react": "^0.460.0",
    "clsx": "^2.1.0",
    "tailwind-merge": "^2.6.0",
    "class-variance-authority": "^0.7.0"
  },
  "devDependencies": {
    "@types/react": "^19.0.0",
    "@types/react-dom": "^19.0.0",
    "@types/node": "^22.0.0",
    "typescript": "~5.7.0",
    "vite": "^6.0.0",
    "@vitejs/plugin-react": "^4.3.0",
    "@tailwindcss/vite": "^4.0.0",
    "tailwindcss": "^4.0.0",
    "vitest": "^2.1.0",
    "@testing-library/react": "^16.1.0",
    "@testing-library/jest-dom": "^6.6.0",
    "jsdom": "^25.0.0"
  }
}
```

**CREATE `frontend-admin/vite.config.ts`**

- **IMPLEMENT**: Vite config with React plugin, Tailwind v4 plugin, path alias, proxy for API
- **PATTERN**: Use `@` alias for `./src/*`; proxy `/api` to backend during dev
- **IMPORTS**: `path from "path"`, `react from "@vitejs/plugin-react"`, `tailwindcss from "@tailwindcss/vite"`, `defineConfig from "vite"`
- **GOTCHA**: The `@tailwindcss/vite` plugin is required for Tailwind v4 (replaces PostCSS config); proxy `/api` to `http://localhost:8000` so frontend dev server doesn't need CORS for development
- **VALIDATE**: `cd frontend-admin && npx vite --version` shows Vite 6.x

```typescript
import path from "path"
import tailwindcss from "@tailwindcss/vite"
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 3000,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
})
```

**CREATE `frontend-admin/tsconfig.json`**

- **IMPLEMENT**: TypeScript config following Vite's split config pattern (references `tsconfig.app.json` and `tsconfig.node.json`)
- **PATTERN**: Vite 6 uses split tsconfig; root tsconfig with references
- **IMPORTS**: N/A
- **GOTCHA**: Must include `baseUrl` and `paths` for `@/*` alias
- **VALIDATE**: `cd frontend-admin && npx tsc --noEmit` passes

```json
{
  "files": [],
  "references": [
    { "path": "./tsconfig.app.json" },
    { "path": "./tsconfig.node.json" }
  ],
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**CREATE `frontend-admin/tsconfig.app.json`**

- **IMPLEMENT**: TypeScript config for app source code
- **PATTERN**: Strict mode, JSX react-jsx, ES2020 target
- **VALIDATE**: Same as above

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "noUncheckedSideEffectImports": true,
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  },
  "include": ["src"]
}
```

**CREATE `frontend-admin/tsconfig.node.json`**

- **IMPLEMENT**: TypeScript config for Vite config file
- **VALIDATE**: Same as above

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "lib": ["ES2023"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "isolatedModules": true,
    "moduleDetection": "force",
    "noEmit": true,
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "noUncheckedSideEffectImports": true
  },
  "include": ["vite.config.ts"]
}
```

**CREATE `frontend-admin/index.html`**

- **IMPLEMENT**: Standard Vite HTML entry point
- **PATTERN**: Vite template format with `<div id="root">` and `<script type="module" src="/src/main.tsx">`
- **VALIDATE**: Dev server renders blank page (no errors)

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Quaestio Admin</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

**CREATE `frontend-admin/src/index.css`**

- **IMPLEMENT**: Tailwind v4 import + shadcn/ui CSS variables for theming
- **PATTERN**: Tailwind v4 uses `@import "tailwindcss"` (no `@tailwind base/components/utilities`)
- **IMPORTS**: `tailwindcss`, `tw-animate-css` (from shadcn)
- **GOTCHA**: Tailwind v4 is different from v3 — no `tailwind.config.js`, no `@tailwind` directives; CSS variables define the theme
- **VALIDATE**: Dev server shows styled text

```css
@import "tailwindcss";
@import "tw-animate-css";

@custom-variant dark (&:is(.dark *));

@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-card: var(--card);
  --color-card-foreground: var(--card-foreground);
  --color-popover: var(--popover);
  --color-popover-foreground: var(--popover-foreground);
  --color-primary: var(--primary);
  --color-primary-foreground: var(--primary-foreground);
  --color-secondary: var(--secondary);
  --color-secondary-foreground: var(--secondary-foreground);
  --color-muted: var(--muted);
  --color-muted-foreground: var(--muted-foreground);
  --color-accent: var(--accent);
  --color-accent-foreground: var(--accent-foreground);
  --color-destructive: var(--destructive);
  --color-destructive-foreground: var(--destructive-foreground);
  --color-border: var(--border);
  --color-input: var(--input);
  --color-ring: var(--ring);
  --color-chart-1: var(--chart-1);
  --color-chart-2: var(--chart-2);
  --color-chart-3: var(--chart-3);
  --color-chart-4: var(--chart-4);
  --color-chart-5: var(--chart-5);
  --radius-sm: calc(var(--radius) - 4px);
  --radius-md: calc(var(--radius) - 2px);
  --radius-lg: var(--radius);
  --radius-xl: calc(var(--radius) + 4px);
}

:root {
  --radius: 0.625rem;
  --background: oklch(1 0 0);
  --foreground: oklch(0.145 0 0);
  --card: oklch(1 0 0);
  --card-foreground: oklch(0.145 0 0);
  --popover: oklch(1 0 0);
  --popover-foreground: oklch(0.145 0 0);
  --primary: oklch(0.205 0.042 265.755);
  --primary-foreground: oklch(0.985 0 0);
  --secondary: oklch(0.965 0.001 286.375);
  --secondary-foreground: oklch(0.205 0.042 265.755);
  --muted: oklch(0.965 0.001 286.375);
  --muted-foreground: oklch(0.556 0.019 286.375);
  --accent: oklch(0.965 0.001 286.375);
  --accent-foreground: oklch(0.205 0.042 265.755);
  --destructive: oklch(0.577 0.245 27.325);
  --border: oklch(0.922 0.004 286.375);
  --input: oklch(0.922 0.004 286.375);
  --ring: oklch(0.205 0.042 265.755);
  --chart-1: oklch(0.646 0.222 41.116);
  --chart-2: oklch(0.6 0.118 184.704);
  --chart-3: oklch(0.398 0.07 227.392);
  --chart-4: oklch(0.828 0.189 84.429);
  --chart-5: oklch(0.769 0.188 70.08);
}

.dark {
  --background: oklch(0.145 0 0);
  --foreground: oklch(0.985 0 0);
  --card: oklch(0.205 0.042 265.755);
  --card-foreground: oklch(0.985 0 0);
  --popover: oklch(0.205 0.042 265.755);
  --popover-foreground: oklch(0.985 0 0);
  --primary: oklch(0.922 0.004 286.375);
  --primary-foreground: oklch(0.205 0.042 265.755);
  --secondary: oklch(0.269 0.015 286.375);
  --secondary-foreground: oklch(0.985 0 0);
  --muted: oklch(0.269 0.015 286.375);
  --muted-foreground: oklch(0.708 0.01 286.375);
  --accent: oklch(0.269 0.015 286.375);
  --accent-foreground: oklch(0.985 0 0);
  --destructive: oklch(0.704 0.191 22.216);
  --border: oklch(1 0 0 / 0.1);
  --input: oklch(1 0 0 / 0.15);
  --ring: oklch(0.556 0.019 286.375);
  --chart-1: oklch(0.488 0.243 264.376);
  --chart-2: oklch(0.696 0.17 162.48);
  --chart-3: oklch(0.769 0.188 70.08);
  --chart-4: oklch(0.627 0.265 303.9);
  --chart-5: oklch(0.645 0.246 16.439);
}

* {
  border-color: var(--border);
}

body {
  background-color: var(--background);
  color: var(--foreground);
  font-family: system-ui, sans-serif;
}
```

**CREATE `frontend-admin/src/lib/utils.ts`**

- **IMPLEMENT**: `cn()` utility from shadcn/ui for merging Tailwind classes
- **PATTERN**: Standard shadcn/ui `cn` helper using `clsx` + `tailwind-merge`
- **VALIDATE**: Import works without errors

```typescript
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

**CREATE `frontend-admin/components.json`**

- **IMPLEMENT**: shadcn/ui components.json configuration
- **PATTERN**: Standard shadcn/ui config matching Vite + Tailwind v4
- **VALIDATE**: `npx shadcn@latest add button` succeeds after this is created

```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "default",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "config": "",
    "css": "src/index.css",
    "baseColor": "neutral",
    "cssVariables": true
  },
  "aliases": {
    "utils": "@/lib/utils",
    "components": "@/components"
  }
}
```

**ADD shadcn/ui components** (use CLI to add them)

- **IMPLEMENT**: Run `npx shadcn@latest add button card input badge table dialog toast dropdown-menu`
- **PATTERN**: Each component gets its own file under `src/components/ui/`
- **GOTCHA**: After `npx shadcn@latest init`, these commands add the actual component files; must run `init` first if not already done
- **VALIDATE**: Files exist: `ls src/components/ui/button.tsx`

```
cd frontend-admin && npx shadcn@latest init -y --base-color neutral
cd frontend-admin && npx shadcn@latest add button card input badge table dialog dropdown-menu
```

**CREATE `frontend-admin/vitest.config.ts`** (or add to vite.config.ts)

- **IMPLEMENT**: Vitest config with jsdom environment
- **PATTERN**: Vitest + React Testing Library setup matching project's backend test patterns
- **IMPORTS**: `defineConfig from "vitest/config"`, `react from "@vitejs/plugin-react"`
- **GOTCHA**: Vitest config can be in vite.config.ts or separate file; using `environment: "jsdom"` + `globals: true`
- **VALIDATE**: `cd frontend-admin && npx vitest run` passes (with empty test suite)

```typescript
/// <reference types="vitest/config" />
import { defineConfig } from "vitest/config"
import react from "@vitejs/plugin-react"
import path from "path"

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: ["./src/test/setup.ts"],
  },
})
```

**CREATE `frontend-admin/src/test/setup.ts`**

- **IMPLEMENT**: Test setup file for React Testing Library
- **PATTERN**: Import jest-dom matchers
- **VALIDATE**: Test suite loads without errors

```typescript
import "@testing-library/jest-dom"
```

### Phase 2: Core Infrastructure (API Client, Auth, Hooks)

Build the foundational layers — API client, auth context, React Query hooks.

#### Tasks:

**CREATE `frontend-admin/src/api/client.ts`**

- **IMPLEMENT**: Axios instance with JWT interceptor and 401 redirect
- **PATTERN**: Request interceptor adds Bearer token from localStorage; Response interceptor catches 401 and redirects to `/login`
- **IMPORTS**: `axios from "axios"`
- **GOTCHA**: When Vite proxy is running, use relative URL `/api/...`; for direct backend access, use `http://localhost:8000/api`; the proxy handles `/api` prefix matching the backend's `/api` routes
- **VALIDATE**: Import and create instance without errors

```typescript
import axios from "axios"

const apiClient = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
})

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("token")
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && !window.location.pathname.includes("/login")) {
      localStorage.removeItem("token")
      window.location.href = "/login"
    }
    return Promise.reject(error)
  },
)

export default apiClient
```

**CREATE `frontend-admin/src/api/auth.ts`**

- **IMPLEMENT**: login() function calling POST /api/auth/login
- **PATTERN**: Sends form data (OAuth2PasswordRequestForm format), returns token response
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: Backend uses `OAuth2PasswordRequestForm` which expects `application/x-www-form-urlencoded` — use `FormData` or `URLSearchParams`; the response includes `{access_token, token_type, expires_in}`
- **VALIDATE**: Unit test with mocked axios passes

```typescript
import apiClient from "@/api/client"

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
}

export async function login(username: string, password: string): Promise<LoginResponse> {
  const params = new URLSearchParams()
  params.append("username", username)
  params.append("password", password)

  const response = await apiClient.post<LoginResponse>("/auth/login", params, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  })
  return response.data
}
```

**CREATE `frontend-admin/src/api/documents.ts`**

- **IMPLEMENT**: Document API functions (list, upload, delete, reprocess)
- **PATTERN**: Each function returns typed response matching backend shapes
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: Upload uses `multipart/form-data` (set `Content-Type` to undefined so Axios auto-detects); list accepts optional `status`, `skip`, `limit` query params
- **VALIDATE**: Types match the backend response shapes from `backend/app/api/documents.py`

```typescript
import apiClient from "@/api/client"

export interface DocumentItem {
  id: string
  filename: string
  status: string
  chunk_count: string | null
  created_at: string | null
  metadata: Record<string, unknown>
}

export interface ListDocumentsResponse {
  total: number
  skip: number
  limit: number
  documents: DocumentItem[]
}

export interface UploadResponse {
  id: string
  filename: string
  status: string
  message: string
}

export interface DeleteResponse {
  message: string
}

export interface ReprocessResponse {
  id: string
  filename: string
  status: string
  message: string
}

export async function listDocuments(status?: string, skip = 0, limit = 50): Promise<ListDocumentsResponse> {
  const params: Record<string, string | number> = { skip, limit }
  if (status) params.status = status
  const response = await apiClient.get<ListDocumentsResponse>("/documents/", { params })
  return response.data
}

export async function uploadDocument(file: File): Promise<UploadResponse> {
  const formData = new FormData()
  formData.append("file", file)
  const response = await apiClient.post<UploadResponse>("/documents/upload", formData, {
    headers: { "Content-Type": undefined },
  })
  return response.data
}

export async function deleteDocument(id: string): Promise<DeleteResponse> {
  const response = await apiClient.delete<DeleteResponse>(`/documents/${id}`)
  return response.data
}

export async function reprocessDocument(id: string): Promise<ReprocessResponse> {
  const response = await apiClient.post<ReprocessResponse>(`/documents/reprocess/${id}`)
  return response.data
}
```

**CREATE `frontend-admin/src/api/chat.ts`**

- **IMPLEMENT**: Chat API function calling POST /api/admin/chat (admin chat with sources)
- **PATTERN**: Send query + optional session_id; receive response with sources
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: Backend public chat (`/api/chat`) returns sources too (PRD alignment); we use `/api/admin/chat` since this is the admin interface; session_id is optional
- **VALIDATE**: Types match backend response from `backend/app/api/chat.py`

```typescript
import apiClient from "@/api/client"

export interface ChatSource {
  content_preview: string
  type: string
  document: string
  score: number
}

export interface ChatResponse {
  response: string
  session_id: string | null
  sources: ChatSource[]
}

export interface ChatRequest {
  query: string
  session_id?: string
}

export async function sendChatMessage(query: string, sessionId?: string): Promise<ChatResponse> {
  const body: ChatRequest = { query }
  if (sessionId) body.session_id = sessionId
  const response = await apiClient.post<ChatResponse>("/admin/chat", body)
  return response.data
}
```

**CREATE `frontend-admin/src/hooks/useAuth.ts`**

- **IMPLEMENT**: Auth context + hook providing `{token, login, logout, isAuthenticated}`
- **PATTERN**: React Context + Provider pattern, persisted via localStorage
- **IMPORTS**: `createContext, useContext, useState, useCallback from "react"`, `login as apiLogin from "@/api/auth"`
- **GOTCHA**: Token stored in localStorage; on mount, read existing token; `isAuthenticated` derived from `!!token`; login calls API then stores token
- **VALIDATE**: Can wrap app and consume hook without errors

```typescript
import { createContext, useContext, useState, useCallback, type ReactNode } from "react"
import { login as apiLogin } from "@/api/auth"

interface AuthContextType {
  token: string | null
  isAuthenticated: boolean
  login: (username: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | null>(null)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("token"))

  const login = useCallback(async (username: string, password: string) => {
    const response = await apiLogin(username, password)
    localStorage.setItem("token", response.access_token)
    setToken(response.access_token)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem("token")
    setToken(null)
  }, [])

  return (
    <AuthContext.Provider value={{ token, isAuthenticated: !!token, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextType {
  const context = useContext(AuthContext)
  if (!context) throw new Error("useAuth must be used within an AuthProvider")
  return context
}
```

**CREATE `frontend-admin/src/hooks/useDocuments.ts`**

- **IMPLEMENT**: React Query hooks for document operations
- **PATTERN**: `useQuery` for listing, `useMutation` for upload/delete/reprocess with cache invalidation
- **IMPORTS**: `useQuery, useMutation, useQueryClient from "@tanstack/react-query"`, api functions
- **GOTCHA**: After upload/delete/reprocess mutations, invalidate `["documents"]` query key to auto-refresh the list
- **VALIDATE**: Hook returns proper query/mutation objects

```typescript
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { listDocuments, uploadDocument, deleteDocument, reprocessDocument } from "@/api/documents"

export function useDocuments(status?: string) {
  return useQuery({
    queryKey: ["documents", status],
    queryFn: () => listDocuments(status),
  })
}

export function useUploadDocument() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (file: File) => uploadDocument(file),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
    },
  })
}

export function useDeleteDocument() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => deleteDocument(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
    },
  })
}

export function useReprocessDocument() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => reprocessDocument(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
    },
  })
}
```

**CREATE `frontend-admin/src/hooks/useStats.ts`**

- **IMPLEMENT**: React Query hook for admin stats
- **PATTERN**: `useQuery` calling GET /api/admin/stats
- **IMPORTS**: `useQuery from "@tanstack/react-query"`, `apiClient from "@/api/client"`
- **VALIDATE**: Returns typed stats data

```typescript
import { useQuery } from "@tanstack/react-query"
import apiClient from "@/api/client"

export interface AdminStats {
  total_documents: number
  ready_documents: number
  failed_documents: number
  processing_documents: number
  total_chunks: number
  total_queries: number
}

export function useStats() {
  return useQuery({
    queryKey: ["admin", "stats"],
    queryFn: async () => {
      const response = await apiClient.get<AdminStats>("/admin/stats")
      return response.data
    },
    refetchInterval: 10_000,
  })
}
```

### Phase 3: Pages (UI Implementation)

Build all 4 pages using shadcn/ui components.

#### Tasks:

**CREATE `frontend-admin/src/pages/Login.tsx`**

- **IMPLEMENT**: Login form with username/password fields, submit calls `useAuth().login()`, redirects to `/` on success
- **PATTERN**: Card component wrapping form; use shadcn `Button`, `Input`, `Card`; show error toast on failure
- **IMPORTS**: `useState from "react"`, `useNavigate from "react-router"`, `useAuth from "@/hooks/useAuth"`, `toast from "sonner"`, shadcn components
- **GOTCHA**: Form uses `onSubmit` handler, not React Router form; show loading state on button while logging in; redirect to `/dashboard` after success; if already authenticated, redirect immediately
- **VALIDATE**: Renders login form, submit calls API

**CREATE `frontend-admin/src/pages/Dashboard.tsx`**

- **IMPLEMENT**: Stats dashboard with 5 stat cards (Total, Ready, Failed, Processing, Chunks)
- **PATTERN**: Grid layout with shadcn `Card` components; loading skeleton while fetching; auto-refreshes every 10s
- **IMPORTS**: `useStats from "@/hooks/useStats"`, shadcn `Card, CardHeader, CardTitle, CardContent`
- **GOTCHA**: Use `lucide-react` icons (FileText, CheckCircle, XCircle, Clock, Layers); handle `isPending` and `isError` states
- **VALIDATE**: Renders 5 stat cards with data from API

**CREATE `frontend-admin/src/pages/Documents.tsx`**

- **IMPLEMENT**: Documents page with upload zone + document table
- **PATTERN**: 
  - Upload zone at top: drag-and-drop area (or click to select), shows "Processing..." while uploading
  - Table below: columns for filename, status (color-coded badge), chunk count, created date, actions (delete, reprocess)
  - Status filter dropdown above table
  - Delete confirmation dialog
  - Polling or manual refresh after upload
- **IMPORTS**: `useDocuments, useUploadDocument, useDeleteDocument, useReprocessDocument from "@/hooks/useDocuments"`, shadcn `Table, Badge, Button, Dialog` and `sonner toast`
- **GOTCHA**: Upload returns 202 with status "processing" — the list shows "processing" until background task finishes; background polling via `refetchInterval` on `useDocuments` (e.g., 5s when any doc is "processing"); file type validation client-side before upload (PDF, DOCX, TXT, MD, max 50MB)
- **VALIDATE**: Can upload a PDF, see it appear in table with "processing" badge, see it change to "ready"

**CREATE `frontend-admin/src/pages/Chat.tsx`**

- **IMPLEMENT**: Chat interface with message history, input field, source attribution panel
- **PATTERN**: 
  - Message list (scrollable) with user messages (right-aligned) and bot responses (left-aligned)
  - Input field at bottom with send button
  - Toggle button to show/hide source attribution panel
  - Sources shown as expandable cards under each bot message (document name, score, content preview)
  - session_id maintained in local state for conversation continuity
  - Auto-scroll to bottom on new messages
- **IMPORTS**: `useState, useRef, useEffect from "react"`, `sendChatMessage from "@/api/chat"`, shadcn components
- **GOTCHA**: Each message in history needs unique id for React keys; session_id is generated once per session (UUID) and reused; sources only shown when toggle is on; `content_preview` truncated to 200 chars (backend already does this)
- **VALIDATE**: Can send message, see response with sources

### Phase 4: Integration (App Shell, Routing, Entry Point)

Wire everything together — auth-guarded routes, side navigation, query client, entry point.

#### Tasks:

**CREATE `frontend-admin/src/App.tsx`**

- **IMPLEMENT**: Root component with QueryClientProvider, AuthProvider, Router
- **PATTERN**: `createBrowserRouter` for routing + `RouterProvider`; protected routes wrapper
- **IMPORTS**: `QueryClient, QueryClientProvider from "@tanstack/react-query"`, `AuthProvider from "@/hooks/useAuth"`, `createBrowserRouter, RouterProvider, Navigate from "react-router"`, all 4 page components, `ReactQueryDevtools`
- **GOTCHA**: React Router v7 in library mode uses `createBrowserRouter`; protected route logic: check `isAuthenticated`, if false render `<Navigate to="/login" />`; show sidebar navigation for authenticated pages
- **VALIDATE**: App renders without errors, routes work

```typescript
import { createBrowserRouter, RouterProvider, Navigate, Outlet } from "react-router"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { ReactQueryDevtools } from "@tanstack/react-query-devtools"
import { AuthProvider, useAuth } from "@/hooks/useAuth"
import { Login } from "@/pages/Login"
import { Dashboard } from "@/pages/Dashboard"
import { Documents } from "@/pages/Documents"
import { Chat } from "@/pages/Chat"

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5_000,
      retry: 1,
    },
  },
})

function ProtectedLayout() {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) return <Navigate to="/login" replace />
  return (
    <div className="flex h-screen">
      {/* Sidebar */}
      <aside className="w-64 border-r p-4 flex flex-col gap-2">
        <h1 className="text-xl font-bold mb-4">Quaestio</h1>
        <nav className="flex flex-col gap-2">
          <a href="/dashboard" className="p-2 rounded hover:bg-muted">Dashboard</a>
          <a href="/documents" className="p-2 rounded hover:bg-muted">Documents</a>
          <a href="/chat" className="p-2 rounded hover:bg-muted">Chat</a>
        </nav>
      </aside>
      {/* Main content */}
      <main className="flex-1 overflow-auto p-6">
        <Outlet />
      </main>
    </div>
  )
}

const router = createBrowserRouter([
  { path: "/login", element: <Login /> },
  {
    path: "/",
    element: <ProtectedLayout />,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: "dashboard", element: <Dashboard /> },
      { path: "documents", element: <Documents /> },
      { path: "chat", element: <Chat /> },
    ],
  },
])

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
      </AuthProvider>
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  )
}
```

**UPDATE `frontend-admin/src/main.tsx`**

- **IMPLEMENT**: Entry point rendering `<App />`
- **PATTERN**: Standard Vite React entry
- **VALIDATE**: Dev server shows app

```typescript
import { StrictMode } from "react"
import { createRoot } from "react-dom/client"
import "@/index.css"
import { App } from "@/App"

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```

**CREATE `frontend-admin/src/components/layout/Sidebar.tsx`** (optional refinement of ProtectedLayout)

- **IMPLEMENT**: Sidebar navigation with active route highlighting and logout button
- **PATTERN**: Extract sidebar from inline layout in App.tsx for maintainability
- **IMPORTS**: `useAuth from "@/hooks/useAuth"`, `useLocation, Link from "react-router"`, `lucide-react` icons
- **VALIDATE**: Navigation highlights active page, logout works

### Phase 5: Docker & Integration

Containerize the frontend for Docker Compose.

#### Tasks:

**CREATE `frontend-admin/Dockerfile`**

- **IMPLEMENT**: Multi-stage Docker build (Node build → Nginx serve)
- **PATTERN**: Stage 1 builds with `npm run build`; Stage 2 serves static files via Nginx
- **IMPORTS**: `node:22-alpine` for build, `nginx:alpine` for serve
- **GOTCHA**: Nginx config must proxy `/api` to backend; need default.conf for Nginx; CORS handled by backend; frontend served on port 80 inside container
- **VALIDATE**: `docker build -t quaestio-frontend ./frontend-admin` succeeds

```dockerfile
# Build stage
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json ./
RUN npm install
COPY . .
RUN npm run build

# Serve stage
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

**CREATE `frontend-admin/nginx.conf`**

- **IMPLEMENT**: Nginx config with API proxy
- **PATTERN**: Serve static files, proxy `/api` to backend service in Docker network
- **VALIDATE**: `docker run -p 3000:80 quaestio-frontend` serves the app

```
server {
    listen 80;
    server_name localhost;

    location / {
        root /usr/share/nginx/html;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

**UPDATE `docker-compose.yml`** (root project)

- **IMPLEMENT**: Add frontend-admin service
- **PATTERN**: Follow existing service definitions (backend service as reference)
- **GOTCHA**: Add `depends_on: [backend]`; map port `3000:80`; pass `ALLOWED_ORIGINS` env if needed
- **VALIDATE**: `docker compose config` validates

```yaml
  frontend:
    build:
      context: ./frontend-admin
      dockerfile: Dockerfile
    container_name: quaestio_frontend
    restart: unless-stopped
    ports:
      - "3000:80"
    depends_on:
      - backend
    environment:
      - VITE_API_URL=http://backend:8000
```

**UPDATE `.gitignore`** (root project)

- **IMPLEMENT**: Add frontend-admin patterns
- **PATTERN**: Follow existing .gitignore (Python patterns)
- **VALIDATE**: `.gitignore` correctly excludes node_modules

```
# Frontend
frontend-admin/node_modules/
frontend-admin/dist/
frontend-admin/.env
```

---

## TESTING STRATEGY

### Unit Tests

Test each API module and hook in isolation using Vitest + React Testing Library.

**Target files:**
- `src/api/auth.test.ts` — mock axios, test login sends correct data and handles errors
- `src/api/documents.test.ts` — mock axios, test list/upload/delete/reprocess
- `src/api/chat.test.ts` — mock axios, test sendChatMessage
- `src/hooks/useAuth.test.tsx` — render AuthProvider, test login/logout flow
- `src/pages/Login.test.tsx` — render Login page, test form submission
- `src/pages/Dashboard.test.tsx` — render with mock data, test stats display
- `src/pages/Documents.test.tsx` — render with mock documents, test table rendering
- `src/pages/Chat.test.tsx` — render chat, test message send and source display

### Integration Tests

Manual validation against running backend:
- Full flow: login → upload PDF → wait for processing → query in chat → verify sources

### Edge Cases

- Login with wrong credentials → 401 error toast, stays on login page
- Upload invalid file type → 400 error toast
- Upload >50MB file → 413 error toast
- Delete document → confirmation dialog → success toast → table refreshes
- Chat with empty query → disabled submit button (client-side validation)
- Chat when no documents ingested → response says "I don't have enough information"
- Token expired → 401 from API → redirect to login
- Network error during chat → error toast, message not lost from input
- Multiple rapid uploads → each shows as separate row in table
- Session persistence in chat → session_id maintained across messages

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task 1: CREATE `frontend-admin/` directory and scaffold project

- **IMPLEMENT**: Create the directory tree manually (do NOT use `npm create vite` to avoid interactive prompts)
- **PATTERN**: Follow the directory structure in "New Files to Create" section
- **IMPORTS**: N/A
- **GOTCHA**: `npm create vite@latest frontend-admin -- --template react-ts` can be used but will create slightly different file structure — the plan's structure is authoritative
- **VALIDATE**: `ls frontend-admin/src/` shows the directory exists

### Task 2: CREATE `frontend-admin/package.json`

- **IMPLEMENT**: Use the exact JSON from Phase 1 above
- **PATTERN**: N/A
- **IMPORTS**: N/A
- **GOTCHA**: Versions should be ^ ranges, not pinned; run `npm install` after creation
- **VALIDATE**: `cd frontend-admin && npm install` exits cleanly

### Task 3: CREATE config files (`vite.config.ts`, `tsconfig.json`, `tsconfig.app.json`, `tsconfig.node.json`, `components.json`, `.gitignore`)

- **IMPLEMENT**: Create all 6 config files with exact content from Phase 1
- **PATTERN**: N/A
- **IMPORTS**: N/A
- **GOTCHA**: Ensure `@tailwindcss/vite` plugin is in vite.config.ts — this is Tailwind v4, NOT PostCSS; `components.json` is required for shadcn/ui CLI
- **VALIDATE**: `cd frontend-admin && npx vite --version` shows Vite 6

### Task 4: CREATE `frontend-admin/index.html` and `src/main.tsx`

- **IMPLEMENT**: Standard Vite HTML entry + React entry point
- **PATTERN**: Match Vite template structure
- **IMPORTS**: N/A
- **GOTCHA**: `script` tag must have `type="module"` and point to `/src/main.tsx`
- **VALIDATE**: `cd frontend-admin && npx vite build` succeeds

### Task 5: CREATE `frontend-admin/src/index.css` with Tailwind v4 + shadcn CSS vars

- **IMPLEMENT**: Full CSS from Phase 1 including all CSS variable definitions
- **PATTERN**: Tailwind v4 `@import "tailwindcss"` (NOT `@tailwind base/components/utilities`)
- **IMPORTS**: N/A
- **GOTCHA**: Tailwind v4 uses `@import "tailwindcss"` as the ONLY directive; no `tailwind.config.js` needed; CSS variables define the visual theme
- **VALIDATE**: `cd frontend-admin && npx vite build` succeeds (CSS compiles)

### Task 6: CREATE `frontend-admin/src/lib/utils.ts`

- **IMPLEMENT**: `cn()` utility using `clsx` + `tailwind-merge`
- **PATTERN**: Standard shadcn/ui utility
- **IMPORTS**: `clsx, type ClassValue from "clsx"`, `twMerge from "tailwind-merge"`
- **GOTCHA**: The function is `twMerge(clsx(...inputs))` — order matters
- **VALIDATE**: Import works in any component

### Task 7: ADD shadcn/ui components via CLI

- **IMPLEMENT**: Run `npx shadcn@latest init` first, then add components
- **PATTERN**: CLI adds files to `src/components/ui/`
- **IMPORTS**: Components auto-generated
- **GOTCHA**: `init` may ask interactive questions — use `--yes` flag; after init, add components: `button`, `card`, `input`, `badge`, `table`, `dialog`, `dropdown-menu` (add `sonner` for toast)
- **VALIDATE**: `ls frontend-admin/src/components/ui/` shows all component files

```
cd frontend-admin && npx shadcn@latest init --yes
cd frontend-admin && npx shadcn@latest add button card input badge table dialog dropdown-menu sonner
```

### Task 8: CREATE `src/api/client.ts`

- **IMPLEMENT**: Axios instance with JWT interceptor and 401 redirect
- **PATTERN**: See Phase 2 for exact code
- **IMPORTS**: `axios from "axios"`
- **GOTCHA**: Base URL is `/api` (Vite proxy handles forwarding to backend); 401 check must not redirect if already on `/login`
- **VALIDATE**: `cd frontend-admin && npx vite build` succeeds

### Task 9: CREATE `src/api/auth.ts`

- **IMPLEMENT**: login() function
- **PATTERN**: Backend uses `OAuth2PasswordRequestForm` — sends URLSearchParams, NOT JSON
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: Content-Type must be `application/x-www-form-urlencoded`; response has `access_token`, `token_type`, `expires_in`
- **VALIDATE**: Unit test passes with mocked axios

### Task 10: CREATE `src/api/documents.ts`

- **IMPLEMENT**: 4 document API functions (list, upload, delete, reprocess)
- **PATTERN**: Each returns typed response matching backend shapes
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: Upload must NOT set Content-Type (let Axios set `multipart/form-data` with boundary); use `undefined` for the header; list uses query params
- **VALIDATE**: Types match backend response shapes from `backend/app/api/documents.py`

### Task 11: CREATE `src/api/chat.ts`

- **IMPLEMENT**: sendChatMessage function
- **PATTERN**: POST JSON body to `/admin/chat`
- **IMPORTS**: `apiClient from "@/api/client"`
- **GOTCHA**: session_id is optional; sources array may be empty
- **VALIDATE**: Types match backend response from `backend/app/api/chat.py`

### Task 12: CREATE `src/hooks/useAuth.ts`

- **IMPLEMENT**: Auth context provider + useAuth hook
- **PATTERN**: React Context with useState; token persisted in localStorage
- **IMPORTS**: `createContext, useContext, useState, useCallback, type ReactNode from "react"`, `login as apiLogin from "@/api/auth"`
- **GOTCHA**: Must export both `AuthProvider` and `useAuth`; `token` state initialized from localStorage; `login` is async (calls API then sets state); `logout` clears localStorage and state
- **VALIDATE**: Can wrap App in `AuthProvider`, any component can call `useAuth()`

### Task 13: CREATE `src/hooks/useDocuments.ts` and `src/hooks/useStats.ts`

- **IMPLEMENT**: React Query hooks for document and stats data
- **PATTERN**: `useQuery` for reads, `useMutation` for writes with cache invalidation
- **IMPORTS**: `useQuery, useMutation, useQueryClient from "@tanstack/react-query"`, api functions
- **GOTCHA**: After upload/delete/reprocess mutations, invalidate `["documents"]` query key; `useStats` has `refetchInterval: 10000` for auto-refresh
- **VALIDATE**: Hooks compile without type errors

### Task 14: CREATE `src/pages/Login.tsx`

- **IMPLEMENT**: Login page with form
- **PATTERN**: Card-centered layout; form with username, password, submit button; error toast on failure
- **IMPORTS**: `useState from "react"`, `useNavigate from "react-router"`, `useAuth from "@/hooks/useAuth"`, `toast from "sonner"`, shadcn components
- **GOTCHA**: Redirect to `/dashboard` on success; if `isAuthenticated` already true, redirect immediately; show loading spinner on submit button during API call
- **VALIDATE**: `cd frontend-admin && npx vite build` succeeds; page renders at `/login`

### Task 15: CREATE `src/pages/Dashboard.tsx`

- **IMPLEMENT**: Stats dashboard with 5 cards
- **PATTERN**: Grid of Card components, each with lucide-react icon + stat value + label
- **IMPORTS**: `useStats from "@/hooks/useStats"`, shadcn `Card`, lucide-react icons
- **GOTCHA**: Handle `isPending` and `isError` states; 5 cards: Total (FileText), Ready (CheckCircle, green), Failed (XCircle, red), Processing (Clock, amber), Chunks (Layers)
- **VALIDATE**: Renders 5 stat cards at `/dashboard`

### Task 16: CREATE `src/pages/Documents.tsx`

- **IMPLEMENT**: Documents page with upload zone + table
- **PATTERN**: Upload zone at top (drag-and-drop + click); filter bar (status dropdown) below; document table with actions
- **IMPORTS**: `useState, useRef, useCallback from "react"`, document hooks, shadcn components, `toast from "sonner"`, `Upload, RefreshCw, Trash2, FileText from "lucide-react"`
- **GOTCHA**: Status badges color: ready=green, processing=amber, failed=red, uploaded/pending=gray; delete requires confirmation dialog; reprocess button only shown for "failed" status; auto-refresh list when any doc is "processing" via `refetchInterval`
- **VALIDATE**: Can upload PDF via drag-and-drop or click; table shows documents; delete triggers confirmation; reprocess works

### Task 17: CREATE `src/pages/Chat.tsx`

- **IMPLEMENT**: Chat page with message history + source attribution
- **PATTERN**: Scrollable message list, input bar at bottom, toggle for source panel
- **IMPORTS**: `useState, useRef, useEffect from "react"`, `sendChatMessage from "@/api/chat"`, shadcn components, `Send, Plus, ChevronDown, ChevronUp from "lucide-react"`
- **GOTCHA**: Generate `sessionId` via `crypto.randomUUID()` once per session (stored in useRef); messages array stores `{id, role, content, sources?}`; auto-scroll to bottom via ref; sources toggle per-message or global; input disabled while waiting for response; handle API errors gracefully
- **VALIDATE**: Can send message and see response; sources toggle works

### Task 18: CREATE `src/App.tsx` (integration)

- **IMPLEMENT**: Root component with QueryClientProvider + AuthProvider + RouterProvider
- **PATTERN**: Layout with sidebar navigation for authenticated pages; ProtectedLayout wrapper
- **IMPORTS**: All from Phase 4 code block above
- **GOTCHA**: React Router v7 in library mode — `createBrowserRouter` returns a router object; use `RouterProvider` NOT `<BrowserRouter>`; sidebar `<Outlet />` for nested routes; protected route check must be inside AuthProvider context
- **VALIDATE**: Navigate between all 4 pages works; unauthenticated users redirected to `/login`

### Task 19: CREATE `frontend-admin/vitest.config.ts` and `src/test/setup.ts`

- **IMPLEMENT**: Vitest config with jsdom environment + React Testing Library setup
- **PATTERN**: Separate vitest.config.ts file (cleaner than merging with vite.config.ts)
- **IMPORTS**: `defineConfig from "vitest/config"`, `react from "@vitejs/plugin-react"`, `path from "path"`
- **GOTCHA**: Resolve alias `@` must match vite.config.ts; `environment: "jsdom"` is required for React component tests; `globals: true` enables `describe/it/expect` without imports
- **VALIDATE**: `cd frontend-admin && npx vitest run` exits cleanly (empty test suite)

### Task 20: CREATE `frontend-admin/Dockerfile` and `nginx.conf`

- **IMPLEMENT**: Multi-stage Docker build + Nginx serve with API proxy
- **PATTERN**: Stage 1: Node build; Stage 2: Nginx serve
- **IMPORTS**: N/A (Dockerfile)
- **GOTCHA**: Nginx config must proxy `/api` to `http://backend:8000` (Docker service name); must handle SPA routing with `try_files $uri $uri/ /index.html`
- **VALIDATE**: `docker build -t quaestio-frontend ./frontend-admin` succeeds

### Task 21: UPDATE `docker-compose.yml` to add frontend service

- **IMPLEMENT**: Add frontend service definition
- **PATTERN**: Follow backend service pattern
- **IMPORTS**: N/A (YAML)
- **GOTCHA**: Depends on backend; port 3000:80; no env vars needed if Vite proxy handles API routing during dev; for Docker, Nginx proxy handles it
- **VALIDATE**: `docker compose config` validates

### Task 22: UPDATE `.gitignore` to exclude frontend patterns

- **IMPLEMENT**: Add frontend-admin/node_modules, dist, .env
- **PATTERN**: Follow existing .gitignore patterns
- **IMPORTS**: N/A
- **GOTCHA**: Must cover both `frontend-admin/node_modules` and any nested node_modules
- **VALIDATE**: `git status` shows no node_modules

---

## VALIDATION COMMANDS

Execute every command to ensure zero regressions and 100% feature correctness.

### Level 1: Syntax & Style

```bash
# TypeScript type-check
cd frontend-admin && npx tsc --noEmit

# Vite build (compiles TS, bundles, verifies imports)
cd frontend-admin && npx vite build
```

### Level 2: Unit Tests

```bash
# Run Vitest test suite
cd frontend-admin && npx vitest run
```

### Level 3: Integration Tests

```bash
# Verify Docker build
docker build -t quaestio-frontend ./frontend-admin

# Verify Docker Compose config
docker compose config
```

### Level 4: Manual Validation

```bash
# Start backend services (PostgreSQL + Qdrant must be running)
cd backend && uv run uvicorn app.main:app --reload

# Start frontend dev server (in another terminal)
cd frontend-admin && npx vite --port 3000

# Test full flow:
# 1. Open http://localhost:3000/login
# 2. Login with admin credentials
# 3. Verify Dashboard shows stats
# 4. Upload a PDF on Documents page
# 5. Wait for processing → verify "ready" status
# 6. Ask a question on Chat page
# 7. Toggle sources → verify source documents shown
```

### Level 5: Docker Compose Full Stack

```bash
# Start entire stack
docker compose up --build

# Verify frontend accessible
curl -s http://localhost:3000 | head -5

# Verify API proxy works
curl -s http://localhost:3000/api/health
```

---

## ACCEPTANCE CRITERIA

- [ ] Login page renders at `/login`, form submits successfully with valid credentials
- [ ] After login, redirect to `/dashboard`; token persisted in localStorage
- [ ] Dashboard shows 5 stat cards with data from `/api/admin/stats`
- [ ] Documents page shows upload zone (drag-and-drop + click)
- [ ] Document upload triggers ingestion, status transitions visible in table
- [ ] Document delete shows confirmation dialog, removes from list
- [ ] Document reprocess visible for failed documents
- [ ] Chat page sends query to `/api/admin/chat`, displays response
- [ ] Chat sources togglable per conversation
- [ ] Protected routes redirect to `/login` when no token
- [ ] Expired/Invalid token redirects to `/login` on any API call
- [ ] All pages responsive and usable at 1024px+ width
- [ ] `npm run build` succeeds without errors
- [ ] `npx vitest run` passes all tests
- [ ] Docker build succeeds
- [ ] Docker Compose includes frontend service
- [ ] `.gitignore` excludes `node_modules/`, `dist/`, `.env`

---

## COMPLETION CHECKLIST

- [ ] All 22 tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms all 4 pages work
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability

---

## NOTES

### Design Decisions

1. **Vite proxy over CORS for development**: The Vite config proxies `/api` to `http://localhost:8000`, which means the frontend dev server handles all API calls with same-origin semantics. The backend's existing CORS config (`ALLOWED_ORIGINS=http://localhost:3000`) is used when frontend runs separately. In Docker Compose, Nginx handles the proxy.

2. **React Router v7 in library mode**: React Router v7 supports two modes — library mode (like v6) and framework mode (like Next.js). We use library mode since this is a simple SPA without SSR.

3. **Session ID in chat**: Using `crypto.randomUUID()` on first message, stored in a `useRef` to persist across re-renders without causing re-renders. This maintains conversation context.

4. **No file-based routing**: React Router v7 supports file-based routing via Vite plugin, but we use manual route config (`createBrowserRouter`) for simplicity and explicit control.

5. **Tailwind v4 over v3**: The PRD specified Tailwind CSS ^3.4, but Tailwind v4 is the current standard in 2026. Tailwind v4 is simpler (no config file, Vite plugin, CSS-first configuration) and is the version shadcn/ui latest supports. If compatibility issues arise, use `shadcn@2.3.0` with Tailwind v3.

6. **shadcn/ui over manual components**: shadcn/ui provides accessible, customizable components that match the project's need for a professional dashboard. Components are copied into the project (not a dependency), allowing full customization.

7. **React Query over manual fetch**: React Query handles caching, loading states, error states, background refetching, and mutation cache invalidation — all patterns needed by this dashboard. Manual `useEffect` + `useState` would be significantly more code and less reliable.

### Deployment Architecture

```
Browser → Nginx (port 80/3000) → /api/* → Backend (port 8000)
                              → /* → Static files (index.html)
```

In development:
```
Browser → Vite Dev Server (port 3000) → /api/* → Backend (port 8000) [Vite proxy]
```

### Risk Assessment

| Risk | Impact | Likelihood | Mitigation |
|------|--------|------------|------------|
| Tailwind v4 breaking changes | Medium | Low | Test build early; fallback to Tailwind v3 + shadcn v3 |
| React Router v7 API changes | Medium | Low | Pin to v7.0; test routing early |
| shadcn/ui component availability | Low | Low | Components are auto-generated; all used ones are stable |
| Backend API response shape mismatch | High | Medium | Read backend source carefully before implementing API modules |
| JWT interceptor infinite redirect | Medium | Low | Skip 401 redirect when already on `/login` |

### Confidence Score: 8/10

Reasoning: The backend API is stable and well-documented. The frontend uses well-established patterns (React, Vite, Tailwind, shadcn/ui). The main risk is version compatibility between Tailwind v4 + shadcn/ui latest, which should be validated in Task 7. The plan references specific backend files with line numbers for API shape verification.
