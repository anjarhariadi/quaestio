import { describe, it, expect, vi } from "vitest"
import axios from "axios"

vi.mock("@/api/client", () => ({
  default: axios.create(),
}))

import apiClient from "@/api/client"
import { sendChatMessage } from "@/api/chat"

describe("sendChatMessage", () => {
  it("sends query and returns response with sources", async () => {
    const mockPost = vi.spyOn(apiClient, "post").mockResolvedValue({
      data: {
        response: "Answer",
        session_id: "sess-123",
        sources: [{ content_preview: "preview", type: "text", document: "doc.pdf", score: 0.95 }],
      },
    })

    const result = await sendChatMessage("What is X?", "sess-123")

    expect(mockPost).toHaveBeenCalledWith("/admin/chat", {
      query: "What is X?",
      session_id: "sess-123",
    })
    expect(result.response).toBe("Answer")
    expect(result.sources).toHaveLength(1)
  })

  it("works without session_id", async () => {
    const mockPost = vi.spyOn(apiClient, "post").mockResolvedValue({
      data: { response: "Answer", session_id: null, sources: [] },
    })

    const result = await sendChatMessage("Hello")

    expect(mockPost).toHaveBeenCalledWith("/admin/chat", { query: "Hello" })
    expect(result.response).toBe("Answer")
  })
})
