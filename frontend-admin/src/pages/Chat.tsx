import { useState, useRef, useEffect } from "react"
import { sendChatMessage } from "@/api/chat"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Send, ChevronDown, ChevronUp } from "lucide-react"

interface Message {
  id: string
  role: "user" | "assistant"
  content: string
  sources?: Array<{
    content_preview: string
    type: string
    document: string
    score: number
  }>
}

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState("")
  const [loading, setLoading] = useState(false)
  const [showSources, setShowSources] = useState(true)
  const sessionId = useRef<string>(crypto.randomUUID())
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [messages])

  async function handleSend() {
    if (!input.trim() || loading) return

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: "user",
      content: input.trim(),
    }
    setMessages((prev) => [...prev, userMessage])
    setInput("")
    setLoading(true)

    try {
      const result = await sendChatMessage(input.trim(), sessionId.current)
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.response,
        sources: result.sources,
      }
      setMessages((prev) => [...prev, assistantMessage])
    } catch {
      const errorMessage: Message = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: "Sorry, an error occurred while processing your request.",
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex flex-col h-[calc(100vh-8rem)]">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-lg font-semibold">Chat</h2>
        <Button variant="outline" size="sm" onClick={() => setShowSources(!showSources)}>
          {showSources ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
          {showSources ? "Hide Sources" : "Show Sources"}
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto space-y-4 mb-4">
        {messages.length === 0 && (
          <p className="text-center text-muted-foreground mt-8">
            Ask a question about your documents.
          </p>
        )}
        {messages.map((msg) => (
          <div key={msg.id} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
            <Card className={`max-w-[80%] ${msg.role === "user" ? "bg-primary text-primary-foreground" : ""}`}>
              <CardContent className="p-3">
                <p className="whitespace-pre-wrap">{msg.content}</p>
                {showSources && msg.sources && msg.sources.length > 0 && (
                  <div className="mt-3 space-y-2 border-t pt-2">
                    <p className="text-xs font-semibold text-muted-foreground">Sources</p>
                    {msg.sources.map((source, i) => (
                      <div key={i} className="text-xs bg-muted p-2 rounded">
                        <div className="flex items-center gap-2 mb-1">
                          <Badge variant="outline" className="text-[10px]">
                            {source.type}
                          </Badge>
                          <span className="font-medium truncate">{source.document}</span>
                          <span className="text-muted-foreground ml-auto">
                            {(source.score * 100).toFixed(0)}%
                          </span>
                        </div>
                        <p className="text-muted-foreground line-clamp-2">{source.content_preview}</p>
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          handleSend()
        }}
        className="flex gap-2"
      >
        <Input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your question..."
          disabled={loading}
        />
        <Button type="submit" disabled={loading || !input.trim()}>
          <Send className="h-4 w-4" />
        </Button>
      </form>
    </div>
  )
}
