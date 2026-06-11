import { useRef, useEffect } from "react";
import { useMutation } from "@tanstack/react-query";
import { sendAdminChatApi } from "@/features/chat/api/chat";
import type { ChatResponse, SourceType } from "@/features/chat/schema/chat";
import { ChatForm } from "@/features/chat/components/ChatForm";
import { MessageList } from "@/features/chat/components/MessageList";
import { SourcePanel } from "@/features/chat/components/SourcePanel";
import { useState } from "react";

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
    <div className="flex flex-1 gap-6 overflow-auto">
      <div className="flex-1 h-[calc(100%-48px)] space-y-2">
        <div className=" h-fit ">
          <h1 className="text-2xl font-bold">Chat</h1>
        </div>
        <div className="flex flex-col h-full rounded-lg border">
          <MessageList messages={messages} />
          <div ref={bottomRef} />
          <div className="border-t p-4">
            <ChatForm onResponse={handleResponse} />
          </div>
        </div>
      </div>
      {sources.length > 0 && (
        <div className="w-80 shrink-0">
          <SourcePanel sources={sources} />
        </div>
      )}
    </div>
  );
}
