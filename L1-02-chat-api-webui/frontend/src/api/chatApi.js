import axios from "axios";

const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export const sendMessage = async (sessionId, message) => {
  const response = await axios.post(`${API_URL}/chat`, {
    session_id: sessionId,
    message: message,
  });

  return response.data;
};