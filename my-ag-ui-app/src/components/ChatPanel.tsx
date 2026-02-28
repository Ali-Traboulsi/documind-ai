"use client";
import { useState } from "react";

export default function ChatPanel({ ragFileId }: { ragFileId: string }) {
  const [message, setMessage] = useState("");
  const [response, setResponse] = useState("");
  const [sessionId] = useState(() => crypto.randomUUID());

  const sendMessage = async () => {
    const res = await fetch("http://127.0.0.1:8000/api/v1/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
      }),
    });

    const data = await res.json();
    setResponse(data.response);
  };

  return (
    <div className="p-4 border rounded-md">
      <input
        className="border p-2 w-full"
        value={message}
        onChange={(e) => setMessage(e.target.value)}
        placeholder="Ask about the document..."
      />
      <button
        onClick={sendMessage}
        className="mt-2 bg-blue-500 text-white px-4 py-2 rounded"
      >
        Ask
      </button>

      {response && (
        <div className="mt-4 bg-gray-100 p-3 rounded">{response}</div>
      )}
    </div>
  );
}
