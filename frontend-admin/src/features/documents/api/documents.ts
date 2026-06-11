import apiClient from "@/lib/api-client"
import type { DocumentsListResponse } from "@/features/documents/schema/document"

export async function getDocumentsApi(params?: {
  status?: string
  skip?: number
  limit?: number
}): Promise<DocumentsListResponse> {
  const { data } = await apiClient.get("/api/documents/", { params })
  return data
}

export async function uploadDocumentApi(
  file: File
): Promise<{ id: string; filename: string; status: string; message: string }> {
  const formData = new FormData()
  formData.append("file", file)
  const { data } = await apiClient.post("/api/documents/upload", formData)
  return data
}

export async function deleteDocumentApi(id: string): Promise<{ message: string }> {
  const { data } = await apiClient.delete(`/api/documents/${id}`)
  return data
}

export async function reprocessDocumentApi(
  id: string
): Promise<{ id: string; filename: string; status: string; message: string }> {
  const { data } = await apiClient.post(`/api/documents/reprocess/${id}`)
  return data
}
