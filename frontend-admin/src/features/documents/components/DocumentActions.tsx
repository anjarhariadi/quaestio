import { useState } from "react"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { Button } from "@/components/ui/button"
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog"
import { deleteDocumentApi, reprocessDocumentApi } from "@/features/documents/api/documents"

interface DocumentActionsProps {
  docId: string
}

export function DocumentActions({ docId }: DocumentActionsProps) {
  const queryClient = useQueryClient()
  const [dialogOpen, setDialogOpen] = useState(false)

  const deleteMutation = useMutation({
    mutationFn: () => deleteDocumentApi(docId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
      setDialogOpen(false)
    },
  })

  const reprocessMutation = useMutation({
    mutationFn: () => reprocessDocumentApi(docId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
    },
  })

  return (
    <div className="flex gap-2">
      <Button
        variant="outline"
        size="sm"
        onClick={() => reprocessMutation.mutate()}
        disabled={reprocessMutation.isPending}
      >
        {reprocessMutation.isPending ? "..." : "Reprocess"}
      </Button>
      <Button
        variant="destructive"
        size="sm"
        onClick={() => setDialogOpen(true)}
      >
        Delete
      </Button>
      <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>Delete Document</DialogTitle>
            <DialogDescription>
              Are you sure you want to delete this document? This will also remove all associated
              vectors and chunks. This action cannot be undone.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button variant="outline" onClick={() => setDialogOpen(false)}>
              Cancel
            </Button>
            <Button
              variant="destructive"
              onClick={() => deleteMutation.mutate()}
              disabled={deleteMutation.isPending}
            >
              {deleteMutation.isPending ? "Deleting..." : "Delete"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
