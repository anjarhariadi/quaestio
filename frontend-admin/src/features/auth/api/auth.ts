import apiClient from "@/lib/api-client"

export interface LoginResponse {
  access_token: string
  token_type: string
  expires_in: number
}

export async function loginApi(username: string, password: string): Promise<LoginResponse> {
  const body = new URLSearchParams({ username, password })
  const { data } = await apiClient.post("/api/auth/login", body, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  })
  return data
}
