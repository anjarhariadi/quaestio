import { describe, it, expect, vi, beforeEach } from "vitest"
import axios from "axios"

vi.mock("@/api/client", () => ({
  default: axios.create(),
}))

import apiClient from "@/api/client"
import { login } from "@/api/auth"

describe("login", () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it("sends form-urlencoded data and returns token", async () => {
    const mockPost = vi.spyOn(apiClient, "post").mockResolvedValue({
      data: { access_token: "token123", token_type: "bearer", expires_in: 86400 },
    })

    const result = await login("admin", "password")

    expect(mockPost).toHaveBeenCalledWith(
      "/auth/login",
      expect.any(URLSearchParams),
      { headers: { "Content-Type": "application/x-www-form-urlencoded" } },
    )
    expect(result.access_token).toBe("token123")
  })

  it("throws on invalid credentials", async () => {
    vi.spyOn(apiClient, "post").mockRejectedValue(new Error("401"))

    await expect(login("admin", "wrong")).rejects.toThrow()
  })
})
