import { useCallback, useEffect, useRef, useState } from "react";
import { Upload, FileText, Trash2, Loader2, AlertCircle } from "lucide-react";
import { api } from "../lib/api";

const ACCEPTED = ".pdf,.txt,.csv,.xlsx,.docx,.json";

function statusBadge(status) {
  const styles = {
    indexed: "text-success bg-success/10",
    processing: "text-muted bg-surface2",
    failed: "text-danger bg-danger/10",
  };
  return (
    <span className={`text-xs px-2 py-0.5 rounded ${styles[status] || styles.processing}`}>
      {status}
    </span>
  );
}

export default function Documents() {
  const [documents, setDocuments] = useState([]);
  const [uploading, setUploading] = useState([]); // filenames currently uploading
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState(null);
  const inputRef = useRef(null);

  const refresh = useCallback(async () => {
    try {
      const res = await api.listDocuments();
      setDocuments(res.documents);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  async function handleFiles(fileList) {
    const files = Array.from(fileList);
    setError(null);
    for (const file of files) {
      setUploading((u) => [...u, file.name]);
      try {
        await api.uploadDocument(file);
      } catch (e) {
        setError(`${file.name}: ${e.message}`);
      } finally {
        setUploading((u) => u.filter((n) => n !== file.name));
        refresh();
      }
    }
  }

  async function handleDelete(docId) {
    try {
      await api.deleteDocument(docId);
      refresh();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="w-full h-full overflow-y-auto p-6 sm:p-8 lg:p-12">
      <h1 className="font-voice text-xl mb-4">Documents</h1>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragOver(true);
        }}
        onDragLeave={() => setDragOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragOver(false);
          handleFiles(e.dataTransfer.files);
        }}
        className={`border border-dashed rounded p-8 text-center transition-colors ${
          dragOver ? "border-accent bg-accent/5" : "border-border"
        }`}
      >
        <Upload size={22} className="mx-auto mb-2 text-muted" strokeWidth={1.5} />
        <p className="text-sm text-muted mb-3">Drag and drop files here, or</p>
        <button
          onClick={() => inputRef.current?.click()}
          className="text-sm px-3 py-1.5 rounded border border-border hover:bg-surface2"
        >
          Browse files
        </button>
        <input
          ref={inputRef}
          type="file"
          multiple
          accept={ACCEPTED}
          className="hidden"
          onChange={(e) => e.target.files && handleFiles(e.target.files)}
        />
        <p className="text-xs text-muted mt-3">PDF · TXT · CSV · XLSX · DOCX · JSON, up to 25MB each</p>
      </div>

      {error && (
        <div className="mt-3 flex items-center gap-2 text-sm text-danger">
          <AlertCircle size={14} />
          {error}
        </div>
      )}

      <div className="mt-6 space-y-2">
        {uploading.map((name) => (
          <div key={name} className="flex items-center gap-2 text-sm text-muted p-3">
            <Loader2 size={14} className="animate-spin" />
            Processing {name}…
          </div>
        ))}

        {documents.length === 0 && uploading.length === 0 && (
          <p className="text-sm text-muted">No documents uploaded yet.</p>
        )}

        {documents.map((doc) => (
          <div
            key={doc.doc_id}
            className="flex items-center justify-between bg-surface2 rounded p-3"
          >
            <div className="flex items-center gap-3 min-w-0">
              <FileText size={16} className="text-accent shrink-0" strokeWidth={1.75} />
              <div className="min-w-0">
                <p className="text-sm truncate">{doc.filename}</p>
                <p className="text-xs text-muted">
                  {(doc.size_bytes / 1024).toFixed(0)} KB · {doc.chunk_count} chunks ·{" "}
                  {new Date(doc.upload_date).toLocaleDateString()}
                </p>
                {doc.error && <p className="text-xs text-danger mt-0.5">{doc.error}</p>}
              </div>
            </div>
            <div className="flex items-center gap-3 shrink-0 ml-3">
              {statusBadge(doc.status)}
              <button
                onClick={() => handleDelete(doc.doc_id)}
                aria-label={`Delete ${doc.filename}`}
                className="text-muted hover:text-danger"
              >
                <Trash2 size={16} strokeWidth={1.75} />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
