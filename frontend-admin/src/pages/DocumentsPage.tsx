import { UploadZone } from "@/features/documents/components/UploadZone"
import { DocumentTable } from "@/features/documents/components/DocumentTable"

export function DocumentsPage() {
  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Documents</h1>
      <UploadZone />
      <DocumentTable />
    </div>
  )
}
