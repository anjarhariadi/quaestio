import { useRef, useEffect } from "react";
import { useMutation } from "@tanstack/react-query";
import { sendAdminChatApi } from "@/features/chat/api/chat";
import type { ChatResponse, SourceType } from "@/features/chat/schema/chat";
import { ChatForm } from "@/features/chat/components/ChatForm";
import { MessageList } from "@/features/chat/components/MessageList";
import { SourcePanel } from "@/features/chat/components/SourcePanel";
import { useState } from "react";
import { ScrollArea } from "@/components/ui/scroll-area";

interface Message {
  role: "user" | "assistant";
  content: string;
}

export function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [sources, setSources] = useState<SourceType[]>([]);
  const sessionIdRef = useRef<string | undefined>(undefined);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const mutation = useMutation({
    mutationFn: (query: string) =>
      sendAdminChatApi(query, sessionIdRef.current),
    onSuccess: (data: ChatResponse, query: string) => {
      if (data.session_id) {
        sessionIdRef.current = data.session_id;
      }
      setMessages((prev) => [
        ...prev,
        { role: "user", content: query },
        { role: "assistant", content: data.response },
      ]);
      if (data.sources) {
        setSources(data.sources);
      }
    },
  });

  const handleResponse = (_data: ChatResponse, query: string) => {
    mutation.mutate(query);
  };

  return (
    <div className="flex h-full gap-3">
      <div className="flex flex-col h-full rounded-lg border w-full">
        <div className="flex-1 min-h-0">
          <ScrollArea className=" h-full">
            <MessageList messages={messages} />
            <div ref={bottomRef} />
          </ScrollArea>
        </div>

        <div className="border-t p-4">
          <ChatForm onResponse={handleResponse} />
        </div>
      </div>
      {sources.length > 0 && (
        <ScrollArea className="w-80 shrink-0 h-full">
          <SourcePanel sources={sources} />
        </ScrollArea>
      )}
    </div>
  );
}
