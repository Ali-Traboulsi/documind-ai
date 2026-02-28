"use client";

import { useState } from "react";
import ChatPanel from "../components/ChatPanel";
import UploadPanel from "../components/UploadPanel";

export default function HomePage() {
  const [ragFileId, setRagFileId] = useState<string | null>(null);

  return (
    <div className="p-8 flex flex-col gap-6 max-w-xl mx-auto">
      <h1 className="text-2xl font-bold">Agent Document Chat</h1>

      <UploadPanel onUploaded={(id) => setRagFileId(id)} />

      {ragFileId && <ChatPanel ragFileId={ragFileId} />}
    </div>
  );
}
