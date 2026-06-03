import { useState } from "react";
import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

function TranscriptionCard({ filename }) {
  const [status, setStatus] = useState("idle");
  const [transcript, setTranscript] = useState("");
  const [analysis, setAnalysis] = useState(null);
  const [errorMessage, setErrorMessage] = useState("");

  const handleTranscription = async () => {
    setStatus("loading");
    setTranscript("");
    setAnalysis(null);
    setErrorMessage("");

    try {
      const response = await axios.post(`${API_URL}/transcribe`, {
        filename,
      });

      setTranscript(response.data.transcript);

      const analysisResponse = await axios.post(
        `${API_URL}/analyze-meeting`,
        {
          transcript: response.data.transcript,
        }
      );

      setAnalysis(analysisResponse.data);

      setStatus("success");
    } catch (error) {
      setErrorMessage(
        error.response?.data?.error ??
          "Unable to transcribe the audio. Please try again."
      );
      setStatus("error");
    }
  };

  return (
    <div className="mt-8">
      <button
        className="rounded-xl bg-blue-600 px-6 py-3 font-medium text-white shadow hover:bg-blue-700 transition"
        type="button"
        disabled={status === "loading"}
        onClick={handleTranscription}
      >
        {status === "loading" ? "Analyzing Meeting..." : "Analyze Meeting"}
      </button>

      {status === "error" && (
        <p className="mt-4 text-red-600">{errorMessage}</p>
      )}

      {status === "success" && (
        <div className="mt-8 space-y-6">
          <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
            <h3 className="mb-3 text-xl font-semibold text-gray-900">
              Transcript
            </h3>

            <p className="leading-8 text-gray-700">
              {transcript}
            </p>
          </div>

          {analysis?.summary && (
            <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
              <h3 className="mb-3 text-xl font-semibold text-blue-700">
                Meeting Summary
              </h3>

              <p className="leading-8 text-gray-700">
                {analysis.summary}
              </p>
            </div>
          )}

          {analysis?.decisions_made?.length > 0 && (
            <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
              <h3 className="mb-3 text-xl font-semibold text-amber-600">
                Decisions Made
              </h3>

              <ul className="space-y-2 text-gray-700">
                {analysis.decisions_made.map((decision, index) => (
                  <li key={index}>• {decision}</li>
                ))}
              </ul>
            </div>
          )}

          {analysis?.tasks?.length > 0 && (
            <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
              <h3 className="mb-4 text-xl font-semibold text-emerald-600">
                Action Items
              </h3>

              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead>
                    <tr className="border-b">
                      <th className="py-3 text-left">Owner</th>
                      <th className="py-3 text-left">Task</th>
                      <th className="py-3 text-left">Deadline</th>
                    </tr>
                  </thead>

                  <tbody>
                    {analysis.tasks.map((task, index) => (
                      <tr key={index} className="border-b">
                        <td className="py-3">{task.owner}</td>
                        <td className="py-3">{task.action_item}</td>
                        <td className="py-3">{task.deadline}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
            <h3 className="mb-4 text-xl font-semibold text-purple-600">
              Agent Workflow
            </h3>

            <div className="space-y-3 text-gray-700">
              <p>✅ Whisper Transcription Agent</p>
              <p>✅ Meeting Analysis Agent</p>
              <p>✅ Task Extraction Agent</p>
              <p>🟡 Email Follow-up Agent (Coming Soon)</p>
              <p>🟡 Meeting Knowledge Base Agent (Coming Soon)</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default TranscriptionCard;