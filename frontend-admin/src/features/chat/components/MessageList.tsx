import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import { ScrollArea } from "@/components/ui/scroll-area";

interface Message {
  role: "user" | "assistant";
  content: string;
}

interface MessageListProps {
  messages: Message[];
}

export function MessageList({ messages }: MessageListProps) {
  if (messages.length === 0) {
    return (
      <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
        Ask a question to get started.
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4 p-4">
      {messages.map((msg, i) => (
        <div
          key={i}
          className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
        >
          <div
            className={`max-w-[80%] rounded-lg px-4 py-2 ${
              msg.role === "user"
                ? "bg-primary text-primary-foreground text-sm"
                : "bg-muted text-sm"
            }`}
          >
            {msg.role === "assistant" ? (
              <ReactMarkdown
                remarkPlugins={[remarkGfm, remarkMath]}
                rehypePlugins={[rehypeKatex]}
                components={{
                  code({ className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || "");
                    const isInline = !match;
                    return isInline ? (
                      <code
                        className="rounded bg-muted-foreground/20 px-1 py-0.5 text-xs font-mono"
                        {...props}
                      >
                        {children}
                      </code>
                    ) : (
                      <pre className="overflow-x-auto rounded bg-muted-foreground/10 p-3 text-xs font-mono">
                        <code className={className} {...props}>
                          {children}
                        </code>
                      </pre>
                    );
                  },
                  a({ href, children, ...props }) {
                    return (
                      <a
                        href={href}
                        className="text-primary underline underline-offset-2 hover:text-primary/80"
                        target="_blank"
                        rel="noopener noreferrer"
                        {...props}
                      >
                        {children}
                      </a>
                    );
                  },
                  h1({ children, ...props }) {
                    return (
                      <h1 className="mb-2 mt-4 text-lg font-bold" {...props}>
                        {children}
                      </h1>
                    );
                  },
                  h2({ children, ...props }) {
                    return (
                      <h2 className="mb-2 mt-3 text-base font-bold" {...props}>
                        {children}
                      </h2>
                    );
                  },
                  h3({ children, ...props }) {
                    return (
                      <h3 className="mb-1 mt-2 text-sm font-bold" {...props}>
                        {children}
                      </h3>
                    );
                  },
                  ul({ children, ...props }) {
                    return (
                      <ul className="mb-2 list-disc pl-5" {...props}>
                        {children}
                      </ul>
                    );
                  },
                  ol({ children, ...props }) {
                    return (
                      <ol className="mb-2 list-decimal pl-5" {...props}>
                        {children}
                      </ol>
                    );
                  },
                  li({ children, ...props }) {
                    return (
                      <li className="mb-0.5" {...props}>
                        {children}
                      </li>
                    );
                  },
                  p({ children, ...props }) {
                    return (
                      <p className="mb-2 last:mb-0" {...props}>
                        {children}
                      </p>
                    );
                  },
                  blockquote({ children, ...props }) {
                    return (
                      <blockquote
                        className="mb-2 border-l-2 border-muted-foreground/30 pl-3 text-muted-foreground"
                        {...props}
                      >
                        {children}
                      </blockquote>
                    );
                  },
                  table({ children, ...props }) {
                    return (
                      <div className="mb-2 overflow-x-auto">
                        <table
                          className="w-full border-collapse text-xs"
                          {...props}
                        >
                          {children}
                        </table>
                      </div>
                    );
                  },
                  th({ children, ...props }) {
                    return (
                      <th
                        className="border border-muted-foreground/20 bg-muted px-2 py-1 text-left font-medium"
                        {...props}
                      >
                        {children}
                      </th>
                    );
                  },
                  td({ children, ...props }) {
                    return (
                      <td
                        className="border border-muted-foreground/20 px-2 py-1"
                        {...props}
                      >
                        {children}
                      </td>
                    );
                  },
                  hr(props) {
                    return (
                      <hr
                        className="my-3 border-muted-foreground/20"
                        {...props}
                      />
                    );
                  },
                }}
              >
                {msg.content}
              </ReactMarkdown>
            ) : (
              msg.content
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
