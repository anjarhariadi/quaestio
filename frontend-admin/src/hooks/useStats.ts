import { useQuery } from "@tanstack/react-query"
import apiClient from "@/api/client"

export interface AdminStats {
  total_documents: number
  ready_documents: number
  failed_documents: number
  processing_documents: number
  total_chunks: number
  total_queries: number
}

export function useStats() {
  return useQuery({
    queryKey: ["admin", "stats"],
    queryFn: async () => {
      const response = await apiClient.get<AdminStats>("/admin/stats")
      return response.data
    },
    refetchInterval: 10_000,
  })
}
