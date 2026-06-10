import { describe, it, expect, vi } from "vitest"
import axios from "axios"

vi.mock("@/api/client", () => ({
  default: axios.create(),
}))

import apiClient from "@/api/client"
import { listDocuments, uploadDocument, deleteDocument, reprocessDocument } from "@/api/documents"

describe("documents API", () => {
  it("listDocuments sends correct params", async () => {
    const mockGet = vi.spyOn(apiClient, "get").mockResolvedValue({
      data: { total: 0, skip: 0, limit: 50, documents: [] },
    })

    await listDocuments("ready", 0, 20)

    expect(mockGet).toHaveBeenCalledWith("/documents/", {
      params: { skip: 0, limit: 20, status: "ready" },
    })
  })

  it("uploadDocument sends FormData", async () => {
    const mockPost = vi.spyOn(apiClient, "post").mockResolvedValue({
      data: { id: "1", filename: "test.pdf", status: "processing", message: "Uploaded" },
    })

    const file = new File(["content"], "test.pdf", { type: "application/pdf" })
    const result = await uploadDocument(file)

    expect(mockPost).toHaveBeenCalledWith(
      "/documents/upload",
      expect.any(FormData),
      { headers: { "Content-Type": undefined } },
    )
    expect(result.id).toBe("1")
  })

  it("deleteDocument sends DELETE request", async () => {
    const mockDelete = vi.spyOn(apiClient, "delete").mockResolvedValue({
      data: { message: "Document deleted" },
    })

    const result = await deleteDocument("doc-123")

    expect(mockDelete).toHaveBeenCalledWith("/documents/doc-123")
    expect(result.message).toBe("Document deleted")
  })

  it("reprocessDocument sends POST request", async () => {
    const mockPost = vi.spyOn(apiClient, "post").mockResolvedValue({
      data: { id: "doc-123", filename: "test.pdf", status: "reprocessing", message: "Re-ingestion started" },
    })

    const result = await reprocessDocument("doc-123")

    expect(mockPost).toHaveBeenCalledWith("/documents/reprocess/doc-123")
    expect(result.status).toBe("reprocessing")
  })
})
