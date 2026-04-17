import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
});

export async function uploadCSV(file) {
  const formData = new FormData();
  formData.append("file", file);
  const res = await api.post("/upload", formData);
  return res.data;
}

export async function runQuery(sessionId, question, compareMode, modelA, modelB) {
  const res = await api.post("/query", {
    session_id: sessionId,
    question,
    compare_mode: compareMode,
    model_a: modelA,
    model_b: modelB,
  });
  return res.data;
}

export async function submitFeedback(sessionId, questionIndex, preferredModel, thumbs) {
  const res = await api.post("/feedback", {
    session_id: sessionId,
    question_index: questionIndex,
    preferred_model: preferredModel,
    thumbs,
  });
  return res.data;
}

export async function getHistory(sessionId) {
  const res = await api.get(`/history/${sessionId}`);
  return res.data;
}
