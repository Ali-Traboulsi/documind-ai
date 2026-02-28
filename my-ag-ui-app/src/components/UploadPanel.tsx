"use client";
import { useState } from "react";

export default function UploadPanel({
  onUploaded,
}: {
  onUploaded: (docId: string) => void;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [summary, setSummary] = useState("");

  const handleUpload = async () => {
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch("http://127.0.0.1:8000/api/v1/upload", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();

    console.log("Upload result:", data);

    if (data.status === "success") {
      setSummary(data.source_guide);
      onUploaded(data.upload_details.file_resource_name);
    }
  };

  return (
    <div className="p-4 border rounded-md">
      <input
        type="file"
        onChange={(e) => setFile(e.target.files?.[0] || null)}
      />
      <button
        onClick={handleUpload}
        disabled={loading || !file}
        className="ml-2 px-4 py-2 bg-blue-600 text-white rounded"
      >
        {loading ? "Uploading..." : "Upload"}
      </button>

      <div>
        {summary && (
          <div className="mt-4 p-3 bg-green-50 border rounded">
            <pre className="whitespace-pre-wrap">{summary}</pre>
          </div>
        )}
      </div>
    </div>
  );
}
