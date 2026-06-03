import { useState } from "react";
import axios from "axios";
import TranscriptionCard from "./TranscriptionCard.jsx";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function AudioUpload() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [status, setStatus] = useState("idle");
  const [message, setMessage] = useState("");
  const [uploadedFilename, setUploadedFilename] = useState("");

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0] ?? null);
    setStatus("idle");
    setMessage("");
    setUploadedFilename("");
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setStatus("error");
      setMessage("Please select an mp3 or wav file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setStatus("uploading");
    setMessage("");
    setUploadedFilename("");

    try {
      const response = await axios.post(`${API_URL}/upload-audio`, formData);
      setStatus("success");
      setMessage(response.data.message);
      setUploadedFilename(response.data.filename);
    } catch (error) {
      setStatus("error");
      setMessage(
        error.response?.data?.error ??
          error.response?.data?.detail ??
          "Unable to upload the file. Please try again.",
      );
    }
  };

  return (
    <div className="mt-8 rounded-2xl border border-slate-700 bg-slate-950/70 p-5">
      <h2 className="text-xl font-semibold">Upload Meeting Audio</h2>
      <p className="mt-2 text-sm text-slate-400">Supported formats: mp3, wav</p>

      <input
        className="mt-5 block w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2 text-sm file:mr-4 file:rounded-md file:border-0 file:bg-cyan-400 file:px-3 file:py-2 file:font-semibold file:text-slate-950 hover:file:bg-cyan-300"
        type="file"
        accept=".mp3,.wav,audio/mpeg,audio/wav"
        onChange={handleFileChange}
      />

      <button
        className="mt-4 rounded-lg bg-cyan-400 px-4 py-2 font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-60"
        type="button"
        disabled={status === "uploading"}
        onClick={handleUpload}
      >
        {status === "uploading" ? "Uploading..." : "Upload"}
      </button>

      {status === "success" && (
        <>
          <p className="mt-4 text-sm text-emerald-300">
            {message} Uploaded filename: {uploadedFilename}
          </p>
          <TranscriptionCard filename={uploadedFilename} />
        </>
      )}

      {status === "error" && (
        <p className="mt-4 text-sm text-red-300">{message}</p>
      )}
    </div>
  );
}

export default AudioUpload;
