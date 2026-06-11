import { useQuery } from "@tanstack/react-query"
import { fetchStats } from "@/features/dashboard/api/dashboard"
import { StatsCard } from "@/features/dashboard/components/StatsCard"
import { Skeleton } from "@/components/ui/skeleton"

export function StatsGrid() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["stats"],
    queryFn: fetchStats,
  })

  if (isLoading) {
    return (
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <Skeleton key={i} className="h-32 rounded-xl" />
        ))}
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="rounded-md bg-destructive/10 p-4 text-sm text-destructive">
        Failed to load stats. Make sure the backend is running.
      </div>
    )
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      <StatsCard label="Total Documents" value={data.total_documents} />
      <StatsCard label="Ready Documents" value={data.ready_documents} variant="success" />
      <StatsCard label="Failed Documents" value={data.failed_documents} variant="error" />
      <StatsCard label="Processing" value={data.processing_documents} variant="warning" />
      <StatsCard label="Total Chunks" value={data.total_chunks} />
      <StatsCard label="Total Queries" value={data.total_queries} />
    </div>
  )
}
