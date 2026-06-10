import { describe, it, expect, vi, beforeEach } from "vitest"
import { render, screen, waitFor } from "@testing-library/react"
import userEvent from "@testing-library/user-event"
import { MemoryRouter } from "react-router"
import { Login } from "@/pages/Login"
import { AuthProvider } from "@/hooks/useAuth"
import type { ReactNode } from "react"

const mockNavigate = vi.fn()
vi.mock("react-router", async () => {
  const actual = await vi.importActual("react-router")
  return { ...actual, useNavigate: () => mockNavigate }
})

vi.mock("@/api/auth", () => ({
  login: vi.fn(),
}))

import { login as apiLogin } from "@/api/auth"

function wrapper({ children }: { children: ReactNode }) {
  return (
    <MemoryRouter>
      <AuthProvider>{children}</AuthProvider>
    </MemoryRouter>
  )
}

describe("Login", () => {
  beforeEach(() => {
    localStorage.clear()
    vi.clearAllMocks()
  })

  it("renders login form", () => {
    render(<Login />, { wrapper })
    expect(screen.getByPlaceholderText("Username")).toBeInTheDocument()
    expect(screen.getByPlaceholderText("Password")).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /sign in/i })).toBeInTheDocument()
  })

  it("calls login API on submit", async () => {
    vi.mocked(apiLogin).mockResolvedValue({
      access_token: "token",
      token_type: "bearer",
      expires_in: 86400,
    })

    render(<Login />, { wrapper })
    const user = userEvent.setup()

    await user.type(screen.getByPlaceholderText("Username"), "admin")
    await user.type(screen.getByPlaceholderText("Password"), "password")
    await user.click(screen.getByRole("button", { name: /sign in/i }))

    await waitFor(() => {
      expect(apiLogin).toHaveBeenCalledWith("admin", "password")
    })
  })
})
