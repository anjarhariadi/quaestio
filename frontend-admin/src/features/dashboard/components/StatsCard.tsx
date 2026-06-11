import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface StatsCardProps {
  label: string
  value: number | string
  variant?: "default" | "success" | "error" | "warning"
}

const variantStyles: Record<string, string> = {
  default: "",
  success: "text-green-600",
  error: "text-red-600",
  warning: "text-yellow-600",
}

export function StatsCard({ label, value, variant = "default" }: StatsCardProps) {
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium text-muted-foreground">{label}</CardTitle>
      </CardHeader>
      <CardContent>
        <p className={`text-3xl font-bold ${variantStyles[variant]}`}>{value}</p>
      </CardContent>
    </Card>
  )
}
