export interface ChatRequest {
  query: string
  session_id?: string
}

export interface SourceType {
  content_preview: string
  type: string
  document: string
  score: number
  image_preview?: string
}

export interface ChatResponse {
  response: string
  session_id?: string
  sources?: SourceType[]
}
