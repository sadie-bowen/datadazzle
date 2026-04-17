import { useState } from "react";
import UploadPage from "./pages/UploadPage";
import ExplorePage from "./pages/ExplorePage";
import { uploadCSV } from "./api/client";
import "./App.css";

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [schema, setSchema] = useState(null);
  const [globalHistory, setGlobalHistory] = useState([]);

  const handleUpload = async (file) => {
    try {
      const data = await uploadCSV(file);
      setSessionId(data.session_id);
      setSchema(data);
    } catch (err) {
      console.error("Upload failed:", err);
      alert("Upload failed: " + (err.response?.data?.detail || err.message));
    }
  };

  const handleReset = () => {
    setSessionId(null);
    setSchema(null);
  };

  const addToHistory = (entry) => {
    setGlobalHistory((prev) => [...prev, entry]);
  };

  if (!sessionId) {
    return <UploadPage onSchemaReady={handleUpload} />;
  }

  return (
    <ExplorePage
      sessionId={sessionId}
      schema={schema}
      onReset={handleReset}
      globalHistory={globalHistory}
      onAddHistory={addToHistory}
    />
  );
}
