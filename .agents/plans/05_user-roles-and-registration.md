# Feature: User Roles & Registration (Non-Admin Users)

The following plan should be complete, but it's important that you validate documentation and codebase patterns and task sanity before you start implementing.

Pay special attention to naming of existing utils, types, and models. Import from the right files etc.

## Feature Description

Add role-based user support to Quaestio, enabling non-admin ("user") accounts alongside the existing admin. Currently the system only supports a single admin user seeded from env vars. This feature introduces:

- A `role` field on the `User` model ("admin" | "user")
- Admin-only user registration endpoint
- Role-based authorization dependencies on the backend
- Role-based navigation and route protection on the frontend
- A new Users page (admin-only) for managing regular users

Regular users can log in and use the chat interface but cannot access admin features (Dashboard stats, Document management, Admin chat with sources).

## User Story

As an **admin user**,
I want to **create regular user accounts and have them access only the chat interface**,
So that **employees can query the knowledge base without accessing system administration features**.

## Problem Statement

- All authenticated users are implicitly admins — there is no concept of a "regular user"
- The single admin is seeded from `ADMIN_PASSWORD_HASH` env var; no programmatic user creation exists
- Frontend has no role awareness — `ProtectedRoute` gates all pages equally regardless of user type
- There is no UI for creating or managing user accounts

## Solution Statement

1. **Backend**: Add `role` column to `User` model, seed admin with `role="admin"`, create `POST /api/users/register` (admin-only), update JWT payload to include role, create `get_current_user` dependency, enforce role checks in admin-only endpoints
2. **Frontend**: Decode JWT on the client to extract user info + role, add `AdminRoute` guard, filter nav items by role, create `UsersPage` with user creation dialog, update login redirect to be role-aware
3. **Config**: Keep `ADMIN_PASSWORD_HASH` for initial admin seeding; add no new config vars

## Feature Metadata

**Feature Type**: New Capability
**Estimated Complexity**: Medium
**Primary Systems Affected**: `backend/app/db/models/user.py`, `backend/app/core/security.py`, `backend/app/core/deps.py`, `backend/app/api/auth.py`, `frontend-admin/src/context/AuthContext.tsx`, `frontend-admin/src/router.tsx`, `frontend-admin/src/components/`
**Dependencies**: None (all changes use existing libraries: PyJWT, bcrypt, SQLAlchemy, React, shadcn/ui)

---

## CONTEXT REFERENCES

### Relevant Codebase Files — YOU MUST READ THESE BEFORE IMPLEMENTING!

**Backend — Auth & Security (MUST READ FIRST):**

- `backend/app/db/models/user.py` (all 18 lines) — **Why**: Current User model — must add `role` column
- `backend/app/core/security.py` (all 61 lines) — **Why**: JWT creation, `get_current_admin` — must add `role` to JWT payload, create `get_current_user`
- `backend/app/core/deps.py` (all 18 lines) — **Why**: FastAPI dependency types — must add `CurrentUser`
- `backend/app/api/auth.py` (all 38 lines) — **Why**: Login endpoint — must add registration endpoint
- `backend/app/main.py` (lines 18-38) — **Why**: `_seed_admin_user()` — must set `role="admin"` on seed

**Backend — Admin-Protected Endpoints (need role check):**

- `backend/app/api/documents.py` (lines 1-207) — **Why**: All endpoints use `CurrentAdmin` — will now enforce role
- `backend/app/api/admin.py` (all 42 lines) — **Why**: Stats endpoint uses `CurrentAdmin` — will now enforce role
- `backend/app/api/chat.py` (lines 35-37) — **Why**: Admin chat uses `CurrentAdmin` — will now enforce role

**Backend — Config & Models:**

- `backend/app/core/config.py` (all 43 lines) — **Why**: Already has `ADMIN_PASSWORD_HASH`, `ADMIN_USERNAME` — no changes needed but review
- `backend/app/db/models/__init__.py` (all 12 lines) — **Why**: `create_tables()` — already imports User model

**Backend — Tests (reference pattern):**

- `backend/tests/test_security.py` (all 24 lines) — **Why**: Test pattern for auth functions
- `backend/tests/test_auth.py` (all 24 lines) — **Why**: Test pattern for login endpoint
- `backend/tests/conftest.py` (all 19 lines) — **Why**: Test setup — may need test user fixtures
- `backend/tests/test_documents.py` (all 33 lines) — **Why**: Shows how admin token is created for tests

**Frontend — Auth & Routes (MUST READ FIRST):**

- `frontend-admin/src/context/AuthContext.tsx` (all 35 lines) — **Why**: Auth state management — must add user info + role
- `frontend-admin/src/features/auth/api/auth.ts` (all 15 lines) — **Why**: Login API call
- `frontend-admin/src/features/auth/components/LoginForm.tsx` (all 68 lines) — **Why**: Login form — must capture role on login
- `frontend-admin/src/components/ProtectedRoute.tsx` (all 12 lines) — **Why**: Auth guard — pattern for new AdminRoute
- `frontend-admin/src/components/navItems.ts` (all 9 lines) — **Why**: Navigation items — must be filterable by role
- `frontend-admin/src/components/AppSidebar.tsx` (all 80 lines) — **Why**: Sidebar rendering — must filter nav items by role
- `frontend-admin/src/router.tsx` (all 40 lines) — **Why**: Route definitions — must add `/users` route
- `frontend-admin/src/pages/LoginPage.tsx` (all 23 lines) — **Why**: Login redirect — must be role-aware
- `frontend-admin/src/lib/api-client.ts` (all 26 lines) — **Why**: Axios interceptor — may need JWT decode

**Frontend — UI Patterns (shadcn/ui):**

- `frontend-admin/src/features/documents/components/DocumentTable.tsx` — **Why**: Table pattern for UserTable
- `frontend-admin/src/features/documents/components/DocumentActions.tsx` — **Why**: Action button pattern
- `frontend-admin/src/features/documents/schema/document.ts` (all 15 lines) — **Why**: Frontend schema pattern
- `frontend-admin/src/features/documents/api/documents.ts` (all 32 lines) — **Why**: API call pattern with auth
- `frontend-admin/src/features/dashboard/components/StatsGrid.tsx` — **Why**: Grid/card layout pattern
- `frontend-admin/src/components/ui/dialog.tsx` — **Why**: Dialog component for CreateUser dialog
- `frontend-admin/src/components/ui/table.tsx` — **Why**: Table component for user list

### New Files to Create

- `backend/app/api/users.py` — Admin-only user management endpoints (register, list)
- `frontend-admin/src/features/users/schema/user.ts` — User types + register schema
- `frontend-admin/src/features/users/api/users.ts` — API calls for user management
- `frontend-admin/src/features/users/components/UserTable.tsx` — User list table
- `frontend-admin/src/features/users/components/CreateUserDialog.tsx` — Create user form dialog
- `frontend-admin/src/pages/UsersPage.tsx` — User management page
- `frontend-admin/src/components/AdminRoute.tsx` — Role-based route guard
- `backend/tests/test_users.py` — Tests for registration + role enforcement

### Relevant Documentation (No external docs needed — all patterns exist in codebase)

No external documentation required. All patterns are established in the existing codebase. See "Patterns to Follow" below.

### Patterns to Follow

**Naming Conventions:**
- Backend: `snake_case` for files, functions, variables; `PascalCase` for classes
- Frontend: `camelCase` for JS/TS, `PascalCase` for components, `kebab-case` for files
- API endpoints: `kebab-case` (e.g., `/api/users/register`)
- DB columns: `snake_case` (e.g., `password_hash`, `is_active`)

**Backend Error Handling Pattern** (from `backend/app/api/documents.py:39-44`):
```python
def check_not_processing(doc: Document):
    if doc.status == DocumentStatus.PROCESSING.value:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot perform this action while the document is being processed",
        )
```

**Backend Auth Dependency Pattern** (from `backend/app/core/security.py:43-61`):
```python
async def get_current_admin(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception

    from app.db.session import SessionLocal
    from app.db.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_id).first()
        if not user or not user.is_active:
            raise credentials_exception
        return {"user_id": user_id, "username": user.username}
    finally:
        db.close()
```

**Backend Router Registration Pattern** (from `backend/app/main.py:57-60`):
```python
app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(admin.router)
```

**Backend Pydantic Request/Response Pattern** (from `backend/app/api/chat.py:10-18`):
```python
class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None
```

**Backend Test Fixture Pattern** (from `backend/tests/test_documents.py:1-9`):
```python
import os
from app.core.security import create_access_token
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

token = create_access_token(data={"sub": "admin"})
headers = {"Authorization": f"Bearer {token}"}
```

**Backend Conftest Pattern** (from `backend/tests/conftest.py`):
```python
import os
os.environ.setdefault("JWT_SECRET_KEY", "test_secret_key_32_chars_minimum_12345678")
os.environ.setdefault("ADMIN_PASSWORD_HASH", "$2b...")
# ... other env vars ...
```

**Frontend API Call Pattern** (from `frontend-admin/src/features/documents/api/documents.ts:4-9`):
```typescript
import apiClient from "@/lib/api-client"
export async function getDocumentsApi(params?: { ... }): Promise<ResponseType> {
  const { data } = await apiClient.get("/api/documents/", { params })
  return data
}
```

**Frontend Feature Module Structure** (from `frontend-admin/src/features/documents/`):
```
features/documents/
├── api/documents.ts    — API calls
├── schema/document.ts  — TypeScript types + Zod schemas
├── components/         — UI components
```

**Frontend shadcn Form Pattern** (from `frontend-admin/src/features/auth/components/LoginForm.tsx:15-31`):
```typescript
const form = useForm<FormValues>({
  resolver: zodResolver(schema),
  defaultValues: { ... },
})

async function onSubmit(data: FormValues) {
  try {
    const res = await apiCall(data)
    // handle success
  } catch (err: unknown) {
    // handle error
  }
}
```

**Frontend Protected Route Pattern** (from `frontend-admin/src/components/ProtectedRoute.tsx`):
```tsx
import { Navigate, Outlet } from "react-router-dom"
import { useAuth } from "@/hooks/useAuth"

export function ProtectedRoute() {
  const { isAuthenticated } = useAuth()
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  return <Outlet />
}
```

---

## IMPLEMENTATION PLAN

### Phase 1: Backend — User Model & Auth Changes

Update the User model, authentication logic, and create new dependencies.

**Tasks:**

1. Add `role` field to User model, defaulting to `"user"` with an enum
2. Seed admin user with `role="admin"` in `main.py`
3. Update `create_access_token` to include `role` in JWT payload
4. Create `get_current_user` dependency (any authenticated user)
5. Update `get_current_admin` to check user role from DB
6. Update `CurrentAdmin` type in `deps.py` and add `CurrentUser`

### Phase 2: Backend — User Management API

Create the user management endpoints.

**Tasks:**

1. Create `backend/app/api/users.py` with registration + list endpoints
2. Register the router in `main.py`

### Phase 3: Frontend — Auth Context & Role Awareness

Update the frontend auth layer to handle user roles.

**Tasks:**

1. Update `AuthContext` to store user info (username, role)
2. Add JWT decoding to extract user info on login
3. Create `AdminRoute` component for role-based route protection

### Phase 4: Frontend — User Management UI

Build the user management page.

**Tasks:**

1. Create `features/users/schema/user.ts`
2. Create `features/users/api/users.ts`
3. Create `CreateUserDialog` component
4. Create `UserTable` component
5. Create `UsersPage` page
6. Add `/users` route to router (admin-only)
7. Update nav items to be role-filterable
8. Update sidebar to filter nav items by role
9. Update login redirect to be role-aware

### Phase 5: Testing

Add tests for new functionality.

**Tasks:**

1. Create `backend/tests/test_users.py`
2. Update `conftest.py` fixtures if needed
3. Update test_auth.py if login response changed

---

## STEP-BY-STEP TASKS

IMPORTANT: Execute every task in order, top to bottom. Each task is atomic and independently testable.

### Task 1: UPDATE `backend/app/db/models/user.py`

- **IMPLEMENT**: Add `role` column to `User` model with default `"user"`; add `UserRole` enum
- **PATTERN**: Use same enum pattern as `DocumentStatus` in `backend/app/db/models/document.py:9-14`
- **IMPORTS**: Nothing new needed (enum, Column, String already imported)
- **GOTCHA**: Use `default="user"` at column level; enum values are `"admin"` and `"user"`; existing seed admin user will get default "user" unless the seed explicitly sets role
- **VALIDATE**: `uv run python -c "from app.db.models.user import User, UserRole; print(UserRole.ADMIN.value, UserRole.USER.value)"`

```python
import uuid
import enum
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.db.models import Base


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default=UserRole.USER.value)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"
```

### Task 2: UPDATE `backend/app/main.py`

- **IMPLEMENT**: Set `role=UserRole.ADMIN.value` when seeding admin user
- **PATTERN**: See `backend/app/main.py:18-38` — `_seed_admin_user()` function
- **IMPORTS**: Add `from app.db.models.user import UserRole`
- **GOTCHA**: The seed already creates a `User(...)` without `role`; need to add `role=UserRole.ADMIN.value`
- **VALIDATE**: `uv run python -c "from app.main import app; print('OK')"` — no import errors

Edit the `_seed_admin_user` function:
```python
def _seed_admin_user():
    ...
    user = User(
        username=settings.ADMIN_USERNAME,
        password_hash=settings.ADMIN_PASSWORD_HASH,
        role=UserRole.ADMIN.value,
        is_active=True,
    )
    ...
```

### Task 3: UPDATE `backend/app/core/security.py`

- **IMPLEMENT**: Add `role` to JWT payload in `create_access_token`; create `get_current_user` dependency; update `get_current_admin` to check role
- **PATTERN**: Follow existing `get_current_admin` pattern at `backend/app/core/security.py:43-61`
- **IMPORTS**: Nothing new needed
- **GOTCHA**: `get_current_admin` must first verify user exists (as currently done), then check `user.role == "admin"`. Use 403 for role violations (not 401). `get_current_user` should return `{"user_id": ..., "username": ..., "role": ...}` for frontend use.

Add before `credentials_exception`:
```python
forbidden_exception = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Admin privileges required",
)
```

Update `create_access_token`:
```python
def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "iat": datetime.now(timezone.utc)})
    # data should include "role" key — caller is responsible for passing it
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
```

Add `get_current_user`:
```python
async def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception

    from app.db.session import SessionLocal
    from app.db.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_id).first()
        if not user or not user.is_active:
            raise credentials_exception
        return {"user_id": user_id, "username": user.username, "role": user.role}
    finally:
        db.close()
```

Update `get_current_admin`:
```python
async def get_current_admin(token: str = Depends(oauth2_scheme)):
    payload = decode_token(token)
    if not payload:
        raise credentials_exception
    user_id = payload.get("sub")
    if not user_id:
        raise credentials_exception

    from app.db.session import SessionLocal
    from app.db.models.user import User

    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == user_id).first()
        if not user or not user.is_active:
            raise credentials_exception
        if user.role != UserRole.ADMIN.value:
            raise forbidden_exception
        return {"user_id": user_id, "username": user.username, "role": user.role}
    finally:
        db.close()
```

### Task 4: UPDATE `backend/app/core/deps.py`

- **IMPLEMENT**: Add `CurrentUser` type (any authenticated user); keep `CurrentAdmin` but it now gets the role-checked version
- **PATTERN**: See `backend/app/core/deps.py:15-18`
- **IMPORTS**: Nothing new
- **GOTCHA**: Make sure `CurrentUser` and `CurrentAdmin` return the same shape `Dict[str, Any]`
- **VALIDATE**: `uv run python -c "from app.core.deps import CurrentUser, CurrentAdmin; print('OK')"`

```python
from app.core.security import get_current_admin, get_current_user  # noqa: E402
CurrentAdmin = Annotated[Dict[str, Any], Depends(get_current_admin)]
CurrentUser = Annotated[Dict[str, Any], Depends(get_current_user)]
```

### Task 5: UPDATE `backend/app/api/auth.py`

- **IMPLEMENT**: Add `role` to JWT token data on login
- **PATTERN**: See `backend/app/api/auth.py:9-38`
- **IMPORTS**: Nothing new needed
- **GOTCHA**: Must fetch user from DB to get role before creating token
- **VALIDATE**: `uv run python -c "from app.api.auth import router; print('OK')"`

Add role fetch after finding user:
```python
access_token = create_access_token(data={"sub": user.username, "role": user.role})
return {
    "access_token": access_token,
    "token_type": "bearer",
    "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    "username": user.username,
    "role": user.role,
}
```

Also add `username` and `role` to the login response so frontend can use them immediately without decoding JWT.

### Task 6: UPDATE `backend/app/api/chat.py`

- **IMPLEMENT**: No changes needed — `admin_chat` already uses `CurrentAdmin`, which will now enforce role. Confirm it works.
- **VALIDATE**: `uv run python -c "from app.api.chat import router; print('OK')"`

### Task 7: UPDATE `backend/app/api/documents.py` and `backend/app/api/admin.py`

- **IMPLEMENT**: No changes needed — all endpoints already use `CurrentAdmin` which now enforces role
- **VALIDATE**: `uv run python -c "from app.api.documents import router; from app.api.admin import router; print('OK')"`

### Task 8: CREATE `backend/app/api/users.py`

- **IMPLEMENT**: Admin-only user management endpoints — `POST /api/users/register` and `GET /api/users/`
- **PATTERN**: Follow `backend/app/api/documents.py` for CRUD pattern; follow `backend/app/api/auth.py` for password hashing
- **IMPORTS**: `from fastapi import APIRouter, Depends, HTTPException, status`, `from pydantic import BaseModel`, `from app.core.deps import CurrentAdmin, DbSession`, `from app.core.security import hash_password`, `from app.db.models.user import User, UserRole`
- **GOTCHA**: 
  - Username uniqueness — catch `IntegrityError` and return 409
  - Password must be hashed with `hash_password` before storing
  - Only admins can register new users (enforced by `CurrentAdmin` dep)
  - `POST /api/users/register` returns the created user (without password_hash)
  - `GET /api/users/` returns paginated list (without password_hash)
- **VALIDATE**: `uv run python -c "from app.api.users import router; print('OK')"`

```python
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from app.core.deps import CurrentAdmin, DbSession
from app.core.security import hash_password
from app.db.models.user import User, UserRole

router = APIRouter(prefix="/api/users", tags=["users"])


class RegisterRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: str
    username: str
    role: str
    is_active: bool
    created_at: str | None = None


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(body: RegisterRequest, db: DbSession, _: CurrentAdmin):
    if not body.username.strip():
        raise HTTPException(status_code=400, detail="Username cannot be empty")
    if len(body.password) < 4:
        raise HTTPException(status_code=400, detail="Password must be at least 4 characters")

    user = User(
        username=body.username.strip(),
        password_hash=hash_password(body.password),
        role=UserRole.USER.value,
    )
    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Username already exists")

    return UserResponse(
        id=str(user.id),
        username=user.username,
        role=user.role,
        is_active=user.is_active,
        created_at=user.created_at.isoformat() if user.created_at else None,
    )


@router.get("/")
async def list_users(db: DbSession, _: CurrentAdmin):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return {
        "users": [
            {
                "id": str(u.id),
                "username": u.username,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat() if u.created_at else None,
            }
            for u in users
        ],
        "total": len(users),
    }
```

### Task 9: UPDATE `backend/app/main.py` (register users router)

- **IMPLEMENT**: Add `app.include_router(users.router)` 
- **PATTERN**: See `backend/app/main.py:57-60`
- **IMPORTS**: Add `from app.api import users`
- **VALIDATE**: `uv run python -c "from app.main import app; print(len(app.routes))"` — should have more routes

```python
from app.api import auth, documents, chat, admin, users
...
app.include_router(users.router)
```

### Task 10: UPDATE `frontend-admin/src/context/AuthContext.tsx`

- **IMPLEMENT**: Add user info (username, role) to AuthContext alongside token
- **PATTERN**: Keep existing shape; add `username`, `role`, and `user` fields
- **GOTCHA**: On initial load, decode JWT from localStorage to extract user info. Use a simple base64 decode of the JWT payload (no library needed — `atob(JSON.parse(token.split('.')[1]))`). Store `{ username, role }` in state and localStorage.

```typescript
import { createContext, useState, type ReactNode } from "react"

interface UserInfo {
  username: string
  role: "admin" | "user"
}

interface AuthContextType {
  token: string | null
  isAuthenticated: boolean
  user: UserInfo | null
  login: (token: string) => void
  logout: () => void
}

export const AuthContext = createContext<AuthContextType>({
  token: null,
  isAuthenticated: false,
  user: null,
  login: () => {},
  logout: () => {},
})

function decodeToken(token: string): UserInfo | null {
  try {
    const payload = JSON.parse(atob(token.split(".")[1]))
    return { username: payload.sub || "", role: payload.role || "user" }
  } catch {
    return null
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(() => localStorage.getItem("access_token"))
  const [user, setUser] = useState<UserInfo | null>(() => {
    const t = localStorage.getItem("access_token")
    return t ? decodeToken(t) : null
  })

  const login = (newToken: string, userInfo?: UserInfo) => {
    localStorage.setItem("access_token", newToken)
    setToken(newToken)
    const info = userInfo || decodeToken(newToken)
    if (info) {
      localStorage.setItem("user_info", JSON.stringify(info))
      setUser(info)
    }
  }

  const logout = () => {
    localStorage.removeItem("access_token")
    localStorage.removeItem("user_info")
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ token, isAuthenticated: !!token, user, login, logout }}>
      {children}
    </AuthContext.Provider>
  )
}
```

**IMPORTANT**: The `login` function signature changes from `login(token: string)` to `login(token: string, userInfo?: UserInfo)`. Update all callers.

### Task 11: UPDATE `frontend-admin/src/features/auth/api/auth.ts`

- **IMPLEMENT**: Update `LoginResponse` to include `username` and `role` fields the backend now returns
- **PATTERN**: Follow existing pattern
- **GOTCHA**: The backend API response now includes `username` and `role` in login response

```typescript
export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
  username: string
  role: "admin" | "user"
}
```

### Task 12: UPDATE `frontend-admin/src/features/auth/components/LoginForm.tsx`

- **IMPLEMENT**: Pass user info to `login()` on successful auth
- **PATTERN**: See current form at `frontend-admin/src/features/auth/components/LoginForm.tsx:22-24`
- **GOTCHA**: The backend now returns `username` and `role` in login response
- **VALIDATE**: Login should work end-to-end with token + user info stored

```typescript
const res = await loginApi(data.username, data.password)
login(res.access_token, { username: res.username, role: res.role })
```

### Task 13: CREATE `frontend-admin/src/components/AdminRoute.tsx`

- **IMPLEMENT**: Route guard that checks auth + admin role
- **PATTERN**: Mirror `ProtectedRoute.tsx` but also check `user.role === "admin"`
- **VALIDATE**: Non-admin users redirected to `/chat` instead of seeing admin pages

```tsx
import { Navigate, Outlet } from "react-router-dom"
import { useAuth } from "@/hooks/useAuth"

export function AdminRoute() {
  const { isAuthenticated, user } = useAuth()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (user?.role !== "admin") {
    return <Navigate to="/chat" replace />
  }

  return <Outlet />
}
```

### Task 14: CREATE `frontend-admin/src/features/users/schema/user.ts`

- **IMPLEMENT**: Types for User and registration
- **PATTERN**: Follow `frontend-admin/src/features/documents/schema/document.ts`

```typescript
export interface UserType {
  id: string
  username: string
  role: string
  is_active: boolean
  created_at: string | null
}

export interface RegisterRequest {
  username: string
  password: string
}

export interface UsersListResponse {
  users: UserType[]
  total: number
}
```

### Task 15: CREATE `frontend-admin/src/features/users/api/users.ts`

- **IMPLEMENT**: API calls for user list and registration
- **PATTERN**: Follow `frontend-admin/src/features/documents/api/documents.ts`

```typescript
import apiClient from "@/lib/api-client"
import type { UsersListResponse, RegisterRequest, UserType } from "@/features/users/schema/user"

export async function getUsersApi(): Promise<UsersListResponse> {
  const { data } = await apiClient.get("/api/users/")
  return data
}

export async function registerUserApi(body: RegisterRequest): Promise<UserType> {
  const { data } = await apiClient.post("/api/users/register", body)
  return data
}
```

### Task 16: CREATE `frontend-admin/src/features/users/components/CreateUserDialog.tsx`

- **IMPLEMENT**: Dialog with form for creating a new user
- **PATTERN**: Follow `frontend-admin/src/features/auth/components/LoginForm.tsx` for form pattern; use `Dialog` from `@/components/ui/dialog` for modal; show success toast/notification and refetch user list on success
- **IMPORTS**: Dialog, Button, Input, Field, FieldLabel, FieldError, Controller/useForm, zod, @hookform/resolvers

```tsx
import { useState } from "react"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { useForm, Controller } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"
import { registerUserApi } from "@/features/users/api/users"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Field, FieldLabel, FieldError } from "@/components/ui/field"
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog"

const createUserSchema = z.object({
  username: z.string().min(1, "Username is required"),
  password: z.string().min(4, "Password must be at least 4 characters"),
})

type FormValues = z.infer<typeof createUserSchema>

export function CreateUserDialog() {
  const queryClient = useQueryClient()
  const [open, setOpen] = useState(false)
  const [apiError, setApiError] = useState<string | null>(null)

  const form = useForm<FormValues>({
    resolver: zodResolver(createUserSchema),
    defaultValues: { username: "", password: "" },
  })

  const mutation = useMutation({
    mutationFn: registerUserApi,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] })
      setOpen(false)
      form.reset()
      setApiError(null)
    },
    onError: (err: unknown) => {
      const message =
        err && typeof err === "object" && "response" in err
          ? (err as { response: { data: { detail: string } } }).response?.data?.detail || "Registration failed"
          : "Registration failed"
      setApiError(message)
    },
  })

  const onSubmit = (data: FormValues) => mutation.mutate(data)

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button>Create User</Button>
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Create New User</DialogTitle>
        </DialogHeader>
        <form onSubmit={form.handleSubmit(onSubmit)} className="flex flex-col gap-4">
          {apiError && (
            <div className="rounded-md bg-destructive/10 p-3 text-sm text-destructive">{apiError}</div>
          )}
          <Controller
            name="username"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid}>
                <FieldLabel htmlFor={field.name}>Username</FieldLabel>
                <Input {...field} id={field.name} aria-invalid={fieldState.invalid} />
                {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
              </Field>
            )}
          />
          <Controller
            name="password"
            control={form.control}
            render={({ field, fieldState }) => (
              <Field data-invalid={fieldState.invalid}>
                <FieldLabel htmlFor={field.name}>Password</FieldLabel>
                <Input {...field} id={field.name} type="password" aria-invalid={fieldState.invalid} />
                {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
              </Field>
            )}
          />
          <Button type="submit" disabled={mutation.isPending}>
            {mutation.isPending ? "Creating..." : "Create User"}
          </Button>
        </form>
      </DialogContent>
    </Dialog>
  )
}
```

### Task 17: CREATE `frontend-admin/src/features/users/components/UserTable.tsx`

- **IMPLEMENT**: Simple table displaying users with username, role, status, created date
- **PATTERN**: Follow `frontend-admin/src/features/documents/components/DocumentTable.tsx` pattern — but read it first to understand the exact patterns used
- **VALIDATE**: Table renders without errors, shows users from API

### Task 18: CREATE `frontend-admin/src/pages/UsersPage.tsx`

- **IMPLEMENT**: Page that renders `<CreateUserDialog />` and `<UserTable />`
- **PATTERN**: Follow `frontend-admin/src/pages/DocumentsPage.tsx`

```tsx
import { CreateUserDialog } from "@/features/users/components/CreateUserDialog"
import { UserTable } from "@/features/users/components/UserTable"

export function UsersPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">Users</h2>
        <CreateUserDialog />
      </div>
      <UserTable />
    </div>
  )
}
```

### Task 19: UPDATE `frontend-admin/src/components/navItems.ts`

- **IMPLEMENT**: Add `role` field to nav items so they can be filtered; add "Users" nav item (admin-only)
- **PATTERN**: Keep existing shape but add `roles` field

```typescript
import { FileText, Home, MessageCircle, Users } from "lucide-react";

export interface NavItem {
  to: string
  label: string
  icon: typeof Home
  roles: ("admin" | "user")[]
}

export const navItems: NavItem[] = [
  { to: "/dashboard", label: "Dashboard", icon: Home, roles: ["admin"] },
  { to: "/documents", label: "Documents", icon: FileText, roles: ["admin"] },
  { to: "/chat", label: "Chat", icon: MessageCircle, roles: ["admin", "user"] },
  { to: "/users", label: "Users", icon: Users, roles: ["admin"] },
];
```

### Task 20: UPDATE `frontend-admin/src/components/AppSidebar.tsx`

- **IMPLEMENT**: Filter nav items by current user's role; only show items the user has access to
- **PATTERN**: See current sidebar at `frontend-admin/src/components/AppSidebar.tsx:48-59`

```typescript
const { user, logout } = useAuth();
const allowedItems = navItems.filter((item) => user?.role && item.roles.includes(user.role));

// In the JSX:
{allowedItems.map((item) => { ... })}
```

### Task 21: UPDATE `frontend-admin/src/router.tsx`

- **IMPLEMENT**: Add `/users` route under `AdminRoute` guard; wrap admin-only routes in `AdminRoute`
- **PATTERN**: See current router at `frontend-admin/src/router.tsx:9-39`
- **GOTCHA**: Dashboard, Documents, and Users routes must be wrapped in `AdminRoute`, Chat must be in `ProtectedRoute`

```tsx
import { createBrowserRouter, Navigate } from "react-router-dom"
import { ProtectedRoute } from "@/components/ProtectedRoute"
import { AdminRoute } from "@/components/AdminRoute"
import { Layout } from "@/components/Layout"
import { LoginPage } from "@/pages/LoginPage"
import { DashboardPage } from "@/pages/DashboardPage"
import { DocumentsPage } from "@/pages/DocumentsPage"
import { ChatPage } from "@/pages/ChatPage"
import { UsersPage } from "@/pages/UsersPage"

export const router = createBrowserRouter([
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    element: <ProtectedRoute />,
    children: [
      // Admin-only routes
      {
        element: <AdminRoute />,
        children: [
          {
            element: <Layout />,
            children: [
              { path: "/dashboard", element: <DashboardPage /> },
              { path: "/documents", element: <DocumentsPage /> },
              { path: "/users", element: <UsersPage /> },
            ],
          },
        ],
      },
      // Authenticated user routes (any role)
      {
        element: <Layout />,
        children: [
          { path: "/chat", element: <ChatPage /> },
        ],
      },
    ],
  },
  {
    path: "*",
    element: <Navigate to="/login" replace />,
  },
])
```

### Task 22: UPDATE `frontend-admin/src/pages/LoginPage.tsx`

- **IMPLEMENT**: Redirect authenticated users based on role (admin → /dashboard, user → /chat)
- **PATTERN**: See current `LoginPage.tsx:6-9`
- **GOTCHA**: Need access to `user` from `useAuth()`

```tsx
const { isAuthenticated, user } = useAuth()

if (isAuthenticated) {
  const defaultPath = user?.role === "admin" ? "/dashboard" : "/chat"
  return <Navigate to={defaultPath} replace />
}
```

### Task 23: UPDATE `frontend-admin/src/features/chat/api/chat.ts`

- **IMPLEMENT**: No changes needed — chat page is authenticated but not admin-required
- **VALIDATE**: `npm run build` succeeds from frontend-admin

### Task 24: CREATE `backend/tests/test_users.py`

- **IMPLEMENT**: Tests for user registration endpoint and role enforcement
- **PATTERN**: Follow `backend/tests/test_documents.py` and `backend/tests/test_auth.py`
- **GOTCHA**: Tests need the admin token for admin-only endpoints; test user registration with both valid and invalid data; test that non-admin tokens get 403 on admin endpoints

```python
from app.core.security import create_access_token, hash_password
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal
from app.db.models.user import User

client = TestClient(app)

admin_token = create_access_token(data={"sub": "admin", "role": "admin"})
admin_headers = {"Authorization": f"Bearer {admin_token}"}


def test_register_user_success():
    response = client.post("/api/users/register", json={"username": "newuser", "password": "password123"}, headers=admin_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "newuser"
    assert data["role"] == "user"
    assert "password" not in data  # Should not expose password hash

    # Cleanup
    db = SessionLocal()
    db.query(User).filter(User.username == "newuser").delete()
    db.commit()
    db.close()


def test_register_duplicate_username():
    client.post("/api/users/register", json={"username": "dupuser", "password": "password123"}, headers=admin_headers)
    response = client.post("/api/users/register", json={"username": "dupuser", "password": "password123"}, headers=admin_headers)
    assert response.status_code == 409

    db = SessionLocal()
    db.query(User).filter(User.username == "dupuser").delete()
    db.commit()
    db.close()


def test_register_requires_auth():
    response = client.post("/api/users/register", json={"username": "noauth", "password": "password123"})
    assert response.status_code == 401


def test_register_requires_admin():
    user_token = create_access_token(data={"sub": "regularuser", "role": "user"})
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.post("/api/users/register", json={"username": "shouldfail", "password": "password123"}, headers=headers)
    assert response.status_code == 403


def test_list_users_requires_admin():
    user_token = create_access_token(data={"sub": "regularuser", "role": "user"})
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/users/", headers=headers)
    assert response.status_code == 403


def test_admin_stats_requires_admin_role():
    user_token = create_access_token(data={"sub": "regularuser", "role": "user"})
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/admin/stats", headers=headers)
    assert response.status_code == 403


def test_documents_list_requires_admin_role():
    user_token = create_access_token(data={"sub": "regularuser", "role": "user"})
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/documents/", headers=headers)
    assert response.status_code == 403
```

### Task 25: UPDATE `backend/tests/test_auth.py`

- **IMPLEMENT**: Update login test to verify `role` and `username` in response; add test for non-admin user
- **PATTERN**: Follow existing `test_auth.py` pattern

```python
def test_login_returns_role():
    response = client.post("/api/auth/login", data={"username": "admin", "password": "test_password"})
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"
    assert data["role"] == "admin"
```

---

## TESTING STRATEGY

### Unit Tests

- `test_users.py` — Registration success, duplicate username, missing auth, non-admin rejection
- `test_auth.py` — Updated to verify role/username in login response
- `test_security.py` — `create_access_token` with role in payload, `decode_token` returns role

### Integration Tests

- Full flow: admin login → create user → user login → user cannot access admin endpoints → user can access chat
- Ensure role enforcement applies to ALL admin endpoints: `/api/documents/*`, `/api/admin/*`, `/api/users/*`

### Edge Cases

- Register with empty username → 400
- Register with short password < 4 chars → 400
- Register with existing username → 409
- Non-admin JWT accessing admin endpoints → 403
- Expired/malformed JWT → 401
- User created but inactive → 401
- Admin user removed from DB (seeded admin still works on restart)

---

## VALIDATION COMMANDS

### Level 1: Syntax & Style

```bash
cd backend && uv run ruff check app/ tests/
cd frontend-admin && npm run lint
cd frontend-admin && npx tsc --noEmit
```

### Level 2: Unit Tests

```bash
cd backend && uv run pytest tests/test_users.py -v
cd backend && uv run pytest tests/test_auth.py -v
cd backend && uv run pytest tests/test_security.py -v
```

### Level 3: All Tests

```bash
cd backend && uv run pytest -v
```

### Level 4: Manual Validation

```bash
# Admin creates a user
curl -X POST http://localhost:8000/api/users/register \
  -H "Authorization: Bearer $(curl -s -X POST http://localhost:8000/api/auth/login -d 'username=admin&password=test_password' | python -c 'import sys,json; print(json.load(sys.stdin)[\"access_token\"])')" \
  -H "Content-Type: application/json" \
  -d '{"username": "employee1", "password": "emp1234"}'

# Regular user logs in
curl -s -X POST http://localhost:8000/api/auth/login -d 'username=employee1&password=emp1234' | python -m json.tool

# Regular user tries admin endpoint (should get 403)
curl -s http://localhost:8000/api/admin/stats \
  -H "Authorization: Bearer REGULAR_USER_TOKEN" | python -m json.tool

# Regular user tries chat (should work if chat is made auth-only)
# Note: /api/chat is currently public, but admin endpoints should be protected
curl -s http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer REGULAR_USER_TOKEN" | python -m json.tool
# Expected: {"detail": "Admin privileges required"} (403)
```

### Level 5: Frontend Build

```bash
cd frontend-admin && npm run build
```

---

## ACCEPTANCE CRITERIA

- [ ] User model has `role` column with values "admin" and "user"
- [ ] `POST /api/auth/login` returns `username` and `role` in response
- [ ] `POST /api/users/register` creates user with role="user" (admin-only)
- [ ] `GET /api/users/` lists all users (admin-only)
- [ ] `get_current_admin` returns 403 if user role is not "admin"
- [ ] `get_current_user` returns user info for any authenticated user
- [ ] All existing admin endpoints reject non-admin tokens with 403
- [ ] Frontend AuthContext stores user info (username, role)
- [ ] Frontend sidebar shows only Chat for regular users
- [ ] Frontend sidebar shows Dashboard, Documents, Users, Chat for admins
- [ ] Login redirects admins to /dashboard, regular users to /chat
- [ ] Users page renders with create dialog and user table (admin-only)
- [ ] All existing tests pass
- [ ] New tests cover registration, role enforcement, duplicate usernames
- [ ] Frontend builds without errors

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Manual testing confirms feature works
- [ ] Acceptance criteria all met
- [ ] Code reviewed for quality and maintainability

---

## NOTES

**Design Decision — JWT payload includes role**: The role is embedded in the JWT payload so the frontend can immediately know the user's role without an extra API call. The backend still verifies role from the DB in `get_current_admin` (not trusting the JWT alone) for security.

**Design Decision — AdminRoute wraps admin pages in router**: Rather than adding role checks to every admin page component, the router uses an `AdminRoute` wrapper (analogous to `ProtectedRoute`) around admin-only routes. This keeps role enforcement centralized.

**Design Decision — 403 vs 401**: Return 403 (Forbidden) when a valid token exists but the user lacks the required role. Return 401 (Unauthorized) when the token is missing or invalid. This follows HTTP semantics and makes debugging easier.

**Concern — Database migration**: Since the project uses `Base.metadata.create_all()` on startup (not Alembic), adding a new column to the `User` table requires either:
1. Dropping and recreating the `users` table (acceptable in dev)
2. Manually running `ALTER TABLE users ADD COLUMN role VARCHAR(20) NOT NULL DEFAULT 'user';`

The plan assumes dev environment where `make db-reset && make db-init` is acceptable.

**Concern — Existing users**: After this change, any pre-existing users in the database will get `role=NULL` (no default applied retroactively). The `get_current_admin` check `user.role != UserRole.ADMIN.value` would raise 403 for those users. Run the ALTER TABLE to backfill, or `make db-reset` to recreate.
