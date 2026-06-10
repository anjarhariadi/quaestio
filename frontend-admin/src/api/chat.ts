import apiClient from "@/api/client"

export interface ChatSource {
  content_preview: string
  type: string
  document: string
  score: number
}

export interface ChatResponse {
  response: string
  session_id: string | null
  sources: ChatSource[]
}

export interface ChatRequest {
  query: string
  session_id?: string
}

export async function sendChatMessage(query: string, sessionId?: string): Promise<ChatResponse> {
  const body: ChatRequest = { query }
  if (sessionId) body.session_id = sessionId
  const response = await apiClient.post<ChatResponse>("/admin/chat", body)
  return response.data
}
