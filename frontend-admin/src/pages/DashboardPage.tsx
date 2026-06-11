import { StatsGrid } from "@/features/dashboard/components/StatsGrid"

export function DashboardPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Dashboard</h1>
      <StatsGrid />
    </div>
  )
}
