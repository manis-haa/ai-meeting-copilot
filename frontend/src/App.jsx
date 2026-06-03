import { useEffect, useState } from "react";
import AudioUpload from "./components/AudioUpload.jsx";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const response = await fetch(API_URL);

        if (!response.ok) {
          throw new Error("Backend request failed");
        }

        const data = await response.json();

        setBackendStatus(
          data.message === "AI Meeting Copilot Backend Running"
            ? "Connected"
            : "Unexpected response"
        );
      } catch {
        setBackendStatus("Disconnected");
      }
    };

    checkBackend();
  }, []);

  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-50 via-white to-blue-50">
      <div className="mx-auto max-w-7xl px-8 py-12">
        <div className="mb-10 flex items-center justify-between">
          <div>
            <h1 className="text-6xl font-bold tracking-tight text-slate-900">
              AI Meeting Copilot
            </h1>

            <p className="mt-4 text-lg text-slate-600">
              Automated Meeting Analysis & Action Tracking
            </p>

            <div className="mt-4 flex gap-3">
              <span className="rounded-full bg-blue-100 px-4 py-1 text-sm font-medium text-blue-700">
                Whisper
              </span>

              <span className="rounded-full bg-purple-100 px-4 py-1 text-sm font-medium text-purple-700">
                LangGraph
              </span>

              <span className="rounded-full bg-green-100 px-4 py-1 text-sm font-medium text-green-700">
                Llama 3.2
              </span>
            </div>
          </div>

          <div className="rounded-2xl border border-green-200 bg-white px-6 py-4 shadow-sm">
            <p className="text-sm text-slate-500">Backend Status</p>

            <p className="mt-1 font-semibold text-green-600">
              ● {backendStatus}
            </p>
          </div>
        </div>

        <div className="rounded-3xl border border-slate-200 bg-white p-8 shadow-lg">
          <AudioUpload />
        </div>
      </div>
    </main>
  );
}

export default App;