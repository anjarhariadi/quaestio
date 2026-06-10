import { useState, useRef, useCallback } from "react"
import { useDocuments, useUploadDocument, useDeleteDocument, useReprocessDocument } from "@/hooks/useDocuments"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Badge } from "@/components/ui/badge"
import { Table, TableHeader, TableRow, TableHead, TableBody, TableCell } from "@/components/ui/table"
import {
  Dialog,
  DialogTrigger,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog"
import { Upload, RefreshCw, Trash2 } from "lucide-react"

const statusColors: Record<string, string> = {
  ready: "bg-green-100 text-green-800",
  processing: "bg-amber-100 text-amber-800",
  failed: "bg-red-100 text-red-800",
  uploaded: "bg-gray-100 text-gray-800",
  pending: "bg-gray-100 text-gray-800",
}

export function Documents() {
  const [statusFilter, setStatusFilter] = useState<string | undefined>(undefined)
  const [deleteId, setDeleteId] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const { data, refetch } = useDocuments(statusFilter)
  const uploadMutation = useUploadDocument()
  const deleteMutation = useDeleteDocument()
  const reprocessMutation = useReprocessDocument()

  const hasProcessing = data?.documents?.some((d) => d.status === "processing")
  if (hasProcessing) {
    setTimeout(() => refetch(), 5000)
  }

  const handleFileSelect = useCallback(
    async (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0]
      if (!file) return

      const ext = file.name.split(".").pop()?.toLowerCase()
      if (!["pdf", "docx", "doc", "txt", "md"].includes(ext || "")) {
        toast.error("Invalid file type", { description: "Allowed: PDF, DOCX, TXT, MD" })
        return
      }

      if (file.size > 50 * 1024 * 1024) {
        toast.error("File too large", { description: "Maximum file size is 50MB" })
        return
      }

      uploadMutation.mutate(file, {
        onSuccess: () => {
          toast.success("Upload started", { description: "Document is being processed." })
          refetch()
        },
        onError: () => {
          toast.error("Upload failed")
        },
      })

      if (fileInputRef.current) fileInputRef.current.value = ""
    },
    [uploadMutation, refetch],
  )

  function handleDelete(id: string) {
    deleteMutation.mutate(id, {
      onSuccess: () => {
        toast.success("Document deleted")
        setDeleteId(null)
      },
      onError: () => {
        toast.error("Delete failed")
      },
    })
  }

  function handleReprocess(id: string) {
    reprocessMutation.mutate(id, {
      onSuccess: () => {
        toast.success("Reprocess started")
      },
      onError: () => {
        toast.error("Reprocess failed")
      },
    })
  }

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center gap-4">
        <Input
          ref={fileInputRef}
          type="file"
          accept=".pdf,.docx,.doc,.txt,.md"
          onChange={handleFileSelect}
          className="max-w-sm"
        />
        <Button
          variant="outline"
          onClick={() => fileInputRef.current?.click()}
          className="gap-2"
        >
          <Upload className="h-4 w-4" />
          Upload Document
        </Button>
      </div>

      <div className="flex items-center gap-2">
        <span className="text-sm text-muted-foreground">Filter:</span>
        {[undefined, "ready", "processing", "failed"].map((s) => (
          <Button
            key={s || "all"}
            variant={statusFilter === s ? "default" : "outline"}
            size="sm"
            onClick={() => setStatusFilter(s)}
          >
            {s || "All"}
          </Button>
        ))}
      </div>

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
          {data?.documents?.length === 0 && (
            <TableRow>
              <TableCell colSpan={5} className="text-center text-muted-foreground">
                No documents found.
              </TableCell>
            </TableRow>
          )}
          {data?.documents?.map((doc) => (
            <TableRow key={doc.id}>
              <TableCell className="font-medium">{doc.filename}</TableCell>
              <TableCell>
                <Badge className={statusColors[doc.status] || ""}>{doc.status}</Badge>
              </TableCell>
              <TableCell>{doc.chunk_count || "-"}</TableCell>
              <TableCell>{doc.created_at ? new Date(doc.created_at).toLocaleDateString() : "-"}</TableCell>
              <TableCell className="flex gap-2">
                {doc.status === "failed" && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleReprocess(doc.id)}
                    disabled={reprocessMutation.isPending}
                  >
                    <RefreshCw className="h-4 w-4" />
                  </Button>
                )}
                <Dialog open={deleteId === doc.id} onOpenChange={(open) => !open && setDeleteId(null)}>
                  <DialogTrigger asChild>
                    <Button variant="ghost" size="sm" onClick={() => setDeleteId(doc.id)}>
                      <Trash2 className="h-4 w-4 text-red-500" />
                    </Button>
                  </DialogTrigger>
                  <DialogContent>
                    <DialogHeader>
                      <DialogTitle>Delete Document</DialogTitle>
                      <DialogDescription>
                        Are you sure you want to delete "{doc.filename}"? This will remove all associated vectors
                        and chunks.
                      </DialogDescription>
                    </DialogHeader>
                    <DialogFooter>
                      <Button variant="outline" onClick={() => setDeleteId(null)}>
                        Cancel
                      </Button>
                      <Button variant="destructive" onClick={() => handleDelete(doc.id)}>
                        Delete
                      </Button>
                    </DialogFooter>
                  </DialogContent>
                </Dialog>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </div>
  )
}
