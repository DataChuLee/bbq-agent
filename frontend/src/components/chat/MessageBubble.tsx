import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { ClarificationMessage, TextMessage } from "@/types/chat";
import { AssistantAvatar } from "./AssistantAvatar";
import { SourceList } from "./SourceList";

interface MessageBubbleProps {
  message: TextMessage | ClarificationMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const isClarification = message.type === "clarification";

  if (isUser) {
    return (
      <div className="flex justify-end">
        <div className="max-w-[82%] rounded-2xl rounded-br-md bg-accent px-4 py-2.5 text-white">
          <p className="whitespace-pre-wrap text-[15px] leading-7">{message.content}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex items-start gap-3">
      <AssistantAvatar />
      <div className="max-w-[82%] min-w-0">
        {isClarification && (
          <p className="mb-1.5 text-[13px] font-bold text-accent">조금만 더 알려주세요</p>
        )}
        <div
          className={`rounded-2xl rounded-tl-md px-4 py-3 text-foreground ${
            isClarification ? "border border-accent/30 bg-white" : "bg-surface"
          }`}
        >
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              p: ({ children }) => (
                <p className="mb-2 text-[15px] leading-7 last:mb-0">
                  {children}
                </p>
              ),
              strong: ({ children }) => (
                <strong className="font-bold">{children}</strong>
              ),
              ol: ({ children }) => (
                <ol className="mb-2 list-decimal space-y-1 pl-5 text-[15px] leading-7 last:mb-0">
                  {children}
                </ol>
              ),
              ul: ({ children }) => (
                <ul className="mb-2 list-disc space-y-1 pl-5 text-[15px] leading-7 last:mb-0">
                  {children}
                </ul>
              ),
              li: ({ children }) => <li className="leading-7">{children}</li>,
            }}
          >
            {message.content}
          </ReactMarkdown>
        </div>

        {message.type === "text" &&
          message.role === "assistant" &&
          message.sources &&
          message.sources.length > 0 && (
            <SourceList sources={message.sources} />
          )}
      </div>
    </div>
  );
}
