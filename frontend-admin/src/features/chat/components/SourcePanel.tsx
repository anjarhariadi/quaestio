import type { SourceType } from "@/features/chat/schema/chat"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"

interface SourcePanelProps {
  sources: SourceType[]
}

export function SourcePanel({ sources }: SourcePanelProps) {
  if (sources.length === 0) {
    return null
  }

  return (
    <div className="flex flex-col gap-3">
      <h3 className="text-sm font-semibold">Sources</h3>
      {sources.map((source, i) => (
        <Card key={i}>
          <CardHeader className="p-3 pb-1">
            <CardTitle className="flex items-center gap-2 text-xs font-medium">
              <span className="truncate">{source.document}</span>
              <Badge variant="outline" className="text-[10px]">
                {source.type}
              </Badge>
              <span className="ml-auto text-muted-foreground">
                {(source.score * 100).toFixed(0)}%
              </span>
            </CardTitle>
          </CardHeader>
          <CardContent className="p-3 pt-0">
            <p className="text-xs text-muted-foreground line-clamp-3">
              {source.content_preview}
            </p>
            {source.image_preview && source.type === "image" && (
              <details className="mt-2">
                <summary className="cursor-pointer text-xs text-muted-foreground hover:text-foreground">
                  Show image
                </summary>
                <img
                  src={`data:image/jpeg;base64,${source.image_preview}`}
                  alt="Source image"
                  className="mt-1 max-h-64 w-full rounded border object-contain"
                />
              </details>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  )
}
