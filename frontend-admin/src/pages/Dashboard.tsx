import { useStats } from "@/hooks/useStats"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { FileText, CheckCircle, XCircle, Clock, Layers } from "lucide-react"

const statCards = [
  { key: "total_documents", label: "Total Documents", icon: FileText, color: "" },
  { key: "ready_documents", label: "Ready", icon: CheckCircle, color: "text-green-600" },
  { key: "failed_documents", label: "Failed", icon: XCircle, color: "text-red-600" },
  { key: "processing_documents", label: "Processing", icon: Clock, color: "text-amber-600" },
  { key: "total_chunks", label: "Total Chunks", icon: Layers, color: "" },
] as const

export function Dashboard() {
  const { data, isPending, isError } = useStats()

  if (isPending) {
    return (
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {statCards.map((card) => (
          <Card key={card.key}>
            <CardHeader className="flex-row items-center gap-2 space-y-0">
              <card.icon className="h-5 w-5" />
              <CardTitle className="text-sm font-medium">{card.label}</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-2xl font-bold">...</p>
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  if (isError) {
    return <p className="text-red-600">Failed to load stats.</p>
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      {statCards.map((card) => (
        <Card key={card.key}>
          <CardHeader className="flex-row items-center gap-2 space-y-0">
            <card.icon className={`h-5 w-5 ${card.color}`} />
            <CardTitle className="text-sm font-medium">{card.label}</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-bold">{data?.[card.key] ?? 0}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
