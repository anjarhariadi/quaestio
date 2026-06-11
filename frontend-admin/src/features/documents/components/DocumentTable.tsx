import { useQuery } from "@tanstack/react-query"
import { getDocumentsApi } from "@/features/documents/api/documents"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import { DocumentActions } from "@/features/documents/components/DocumentActions"

const statusVariant: Record<string, "default" | "secondary" | "destructive" | "outline"> = {
  ready: "default",
  processing: "secondary",
  failed: "destructive",
  uploaded: "outline",
}

export function DocumentTable() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["documents"],
    queryFn: () => getDocumentsApi(),
  })

  if (isLoading) {
    return (
      <div className="space-y-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <Skeleton key={i} className="h-12 w-full" />
        ))}
      </div>
    )
  }

  if (error) {
    return (
      <div className="rounded-md bg-destructive/10 p-4 text-sm text-destructive">
        Failed to load documents.
      </div>
    )
  }

  if (!data || data.documents.length === 0) {
    return (
      <div className="rounded-md bg-muted p-6 text-center text-sm text-muted-foreground">
        No documents yet. Upload one above.
      </div>
    )
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead>Filename</TableHead>
          <TableHead>Status</TableHead>
          <TableHead>Chunks</TableHead>
          <TableHead>Created</TableHead>
          <TableHead>Actions</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {data.documents.map((doc) => (
          <TableRow key={doc.id}>
            <TableCell className="font-medium">{doc.filename}</TableCell>
            <TableCell>
              <Badge variant={statusVariant[doc.status] || "outline"}>{doc.status}</Badge>
            </TableCell>
            <TableCell>{doc.chunk_count || "-"}</TableCell>
            <TableCell>
              {doc.created_at ? new Date(doc.created_at).toLocaleDateString() : "-"}
            </TableCell>
            <TableCell>
              <DocumentActions docId={doc.id} />
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
