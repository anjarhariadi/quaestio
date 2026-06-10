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
