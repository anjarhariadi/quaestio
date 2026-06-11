import { Controller, useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import * as z from "zod"
import { useMutation } from "@tanstack/react-query"
import { sendAdminChatApi } from "@/features/chat/api/chat"
import type { ChatResponse } from "@/features/chat/schema/chat"
import { Button } from "@/components/ui/button"
import { Field, FieldError, FieldLabel } from "@/components/ui/field"
import { Textarea } from "@/components/ui/textarea"

const chatSchema = z.object({
  query: z.string().min(1, "Please enter a question"),
})

type ChatFormValues = z.infer<typeof chatSchema>

interface ChatFormProps {
  onResponse: (res: ChatResponse, query: string) => void
}

export function ChatForm({ onResponse }: ChatFormProps) {
  const form = useForm<ChatFormValues>({
    resolver: zodResolver(chatSchema),
    defaultValues: { query: "" },
  })

  const mutation = useMutation({
    mutationFn: (query: string) => sendAdminChatApi(query),
    onSuccess: (data, variables) => {
      onResponse(data, variables)
      form.reset()
    },
  })

  function onSubmit(data: ChatFormValues) {
    mutation.mutate(data.query)
  }

  return (
    <form onSubmit={form.handleSubmit(onSubmit)} className="flex flex-col gap-2">
      <Controller
        name="query"
        control={form.control}
        render={({ field, fieldState }) => (
          <Field data-invalid={fieldState.invalid}>
            <FieldLabel htmlFor={field.name}>Ask a question</FieldLabel>
            <Textarea
              {...field}
              id={field.name}
              placeholder="Type your question..."
              rows={3}
              aria-invalid={fieldState.invalid}
            />
            {fieldState.invalid && <FieldError errors={[fieldState.error]} />}
          </Field>
        )}
      />
      <Button type="submit" disabled={mutation.isPending} className="self-end">
        {mutation.isPending ? "Sending..." : "Send"}
      </Button>
      {mutation.isError && (
        <p className="text-sm text-destructive">
          Failed to get response. Is the backend running?
        </p>
      )}
    </form>
  )
}
