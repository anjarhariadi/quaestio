import apiClient from "@/lib/api-client"
import type { ChatResponse } from "@/features/chat/schema/chat"

export async function sendChatApi(query: string, sessionId?: string): Promise<ChatResponse> {
  const { data } = await apiClient.post("/api/chat", { query, session_id: sessionId })
  return data
}

export async function sendAdminChatApi(query: string, sessionId?: string): Promise<ChatResponse> {
  const { data } = await apiClient.post("/api/admin/chat", { query, session_id: sessionId })
  return data
}
