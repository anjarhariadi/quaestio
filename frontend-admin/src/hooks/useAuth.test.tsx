import { describe, it, expect, vi, beforeEach } from "vitest"
import { renderHook, act } from "@testing-library/react"
import { AuthProvider, useAuth } from "@/hooks/useAuth"
import type { ReactNode } from "react"

vi.mock("@/api/auth", () => ({
  login: vi.fn().mockResolvedValue({ access_token: "test-token", token_type: "bearer", expires_in: 86400 }),
}))

function wrapper({ children }: { children: ReactNode }) {
  return <AuthProvider>{children}</AuthProvider>
}

describe("useAuth", () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it("starts unauthenticated", () => {
    const { result } = renderHook(() => useAuth(), { wrapper })
    expect(result.current.isAuthenticated).toBe(false)
    expect(result.current.token).toBeNull()
  })

  it("login sets token and isAuthenticated", async () => {
    const { result } = renderHook(() => useAuth(), { wrapper })

    await act(async () => {
      await result.current.login("admin", "password")
    })

    expect(result.current.isAuthenticated).toBe(true)
    expect(result.current.token).toBe("test-token")
    expect(localStorage.getItem("token")).toBe("test-token")
  })

  it("logout clears token", async () => {
    localStorage.setItem("token", "test-token")
    const { result } = renderHook(() => useAuth(), { wrapper })

    expect(result.current.isAuthenticated).toBe(true)

    act(() => {
      result.current.logout()
    })

    expect(result.current.isAuthenticated).toBe(false)
    expect(result.current.token).toBeNull()
    expect(localStorage.getItem("token")).toBeNull()
  })

  it("throws without AuthProvider", () => {
    expect(() => renderHook(() => useAuth())).toThrow(
      "useAuth must be used within an AuthProvider",
    )
  })
})
