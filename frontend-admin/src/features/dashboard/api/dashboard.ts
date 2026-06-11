import apiClient from "@/lib/api-client"
import type { StatsResponse } from "@/features/dashboard/schema/stats"

export async function fetchStats(): Promise<StatsResponse> {
  const { data } = await apiClient.get("/api/admin/stats")
  return data
}
