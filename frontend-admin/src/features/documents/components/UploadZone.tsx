import { useState } from "react"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { uploadDocumentApi } from "@/features/documents/api/documents"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"

const ALLOWED_EXTENSIONS = [".pdf", ".docx", ".doc", ".txt", ".md"]
const MAX_FILE_SIZE = 50 * 1024 * 1024

export function UploadZone() {
  const queryClient = useQueryClient()
  const [file, setFile] = useState<File | null>(null)
  const [error, setError] = useState<string | null>(null)

  const mutation = useMutation({
    mutationFn: uploadDocumentApi,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["documents"] })
      setFile(null)
      setError(null)
    },
    onError: (err: unknown) => {
      const message =
        err && typeof err === "object" && "response" in err
          ? (err as { response: { data: { detail: string } } }).response?.data?.detail || "Upload failed"
          : "Upload failed"
      setError(message)
    },
  })

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selected = e.target.files?.[0] || null
    setError(null)

    if (!selected) {
      setFile(null)
      return
    }

    const ext = "." + selected.name.split(".").pop()?.toLowerCase()
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      setError(`File type not allowed. Allowed: ${ALLOWED_EXTENSIONS.join(", ")}`)
      setFile(null)
      return
    }

    if (selected.size > MAX_FILE_SIZE) {
      setError("File exceeds maximum size of 50MB")
      setFile(null)
      return
    }

    setFile(selected)
  }

  const handleUpload = () => {
    if (file) {
      mutation.mutate(file)
    }
  }

  return (
    <div className="rounded-lg border-2 border-dashed p-6">
      <div className="flex flex-col gap-4">
        <Input
          type="file"
          accept={ALLOWED_EXTENSIONS.join(",")}
          onChange={handleFileChange}
        />
        {file && (
          <p className="text-sm text-muted-foreground">
            Selected: {file.name} ({(file.size / 1024 / 1024).toFixed(2)} MB)
          </p>
        )}
        {error && (
          <p className="text-sm text-destructive">{error}</p>
        )}
        {mutation.isPending && (
          <p className="text-sm text-muted-foreground">Uploading and processing...</p>
        )}
        <Button onClick={handleUpload} disabled={!file || mutation.isPending}>
          {mutation.isPending ? "Uploading..." : "Upload Document"}
        </Button>
      </div>
    </div>
  )
}
