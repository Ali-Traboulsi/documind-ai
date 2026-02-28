"use client";
import { useEffect, useRef, useState } from "react";
import type { ChatResponse, Citation } from "../lib/types";

type Message = {
  role: "user" | "assistant";
  text: string;
  citations: Citation[];
};

export default function ChatPanel({ ragFileId }: { ragFileId: string }) {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID());
  const bottomRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to latest message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    // Optimistically add user message
    setMessages((prev) => [
      ...prev,
      { role: "user", text: trimmed, citations: [] },
    ]);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, session_id: sessionId }),
      });

      if (!res.ok) throw new Error(`Server error: ${res.status}`);

      const data: ChatResponse = await res.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.response,
          citations: data.citations ?? [],
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "⚠️ Something went wrong. Please try again.",
          citations: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="flex flex-col gap-4 p-4 border rounded-xl bg-white shadow-sm">
      {/* Message history */}
      <div className="flex flex-col gap-4 max-h-130 overflow-y-auto pr-1">
        {messages.length === 0 && (
          <p className="text-sm text-gray-400 text-center py-8">
            Ask a question about your document…
          </p>
        )}

        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex flex-col gap-2 ${msg.role === "user" ? "items-end" : "items-start"}`}
          >
            {/* Bubble */}
            <div
              className={`max-w-[90%] px-4 py-3 rounded-2xl text-sm whitespace-pre-wrap leading-relaxed ${
                msg.role === "user"
                  ? "bg-blue-600 text-white rounded-br-none"
                  : "bg-gray-100 text-gray-800 rounded-bl-none"
              }`}
            >
              {msg.text}
            </div>

            {/* Citation cards (assistant only) */}
            {msg.role === "assistant" && msg.citations.length > 0 && (
              <div className="flex flex-col gap-1.5 w-full max-w-[90%]">
                <p className="text-xs font-semibold text-gray-500 uppercase tracking-wide">
                  Sources
                </p>
                {msg.citations.map((cit) => (
                  <div
                    key={cit.index}
                    className="flex gap-3 p-3 bg-blue-50 border border-blue-100 rounded-lg text-xs"
                  >
                    {/* Index badge */}
                    <span className="shrink-0 w-6 h-6 flex items-center justify-center bg-blue-600 text-white rounded-full font-bold text-[11px]">
                      {cit.index}
                    </span>

                    <div className="flex flex-col gap-0.5 overflow-hidden">
                      {/* Title / filename */}
                      <span className="font-semibold text-blue-800 truncate">
                        {cit.title || "Document"}
                      </span>

                      {/* Snippet preview */}
                      {cit.snippet && (
                        <span className="text-gray-600 line-clamp-2">
                          {cit.snippet}
                        </span>
                      )}

                      {/* URI link if available */}
                      {cit.uri && (
                        <a
                          href={cit.uri}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-blue-500 hover:underline truncate"
                        >
                          {cit.uri}
                        </a>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}

        {/* Loading indicator */}
        {loading && (
          <div className="flex items-start gap-2">
            <div className="px-4 py-3 bg-gray-100 rounded-2xl rounded-bl-none">
              <span className="flex gap-1">
                {[0, 1, 2].map((d) => (
                  <span
                    key={d}
                    className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"
                    style={{ animationDelay: `${d * 150}ms` }}
                  />
                ))}
              </span>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input row */}
      <div className="flex gap-2 pt-2 border-t">
        <input
          className="flex-1 border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about the document… (Enter to send)"
          disabled={loading}
        />
        <button
          onClick={sendMessage}
          disabled={loading || !input.trim()}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm font-medium disabled:opacity-50 hover:bg-blue-700 transition-colors"
        >
          {loading ? "…" : "Ask"}
        </button>
      </div>
    </div>
  );
}
