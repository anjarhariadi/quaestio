export interface DocumentType {
  id: string
  filename: string
  status: string
  chunk_count: string | null
  created_at: string | null
  metadata: Record<string, unknown>
}

export interface DocumentsListResponse {
  total: number
  skip: number
  limit: number
  documents: DocumentType[]
}
