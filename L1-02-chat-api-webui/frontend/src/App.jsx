import { useState } from "react";
import { v4 as uuidv4 } from "uuid";
import ChatWindow from "./components/ChatWindow";
import "./App.css";

function App() {
  const [sessionId] = useState(() => {
    const savedSessionId = localStorage.getItem("chat_session_id");

    if (savedSessionId) {
      return savedSessionId;
    }

    const newSessionId = uuidv4();
    localStorage.setItem("chat_session_id", newSessionId);

    return newSessionId;
  });

  return (
    <div className="app">
      <ChatWindow sessionId={sessionId} />
    </div>
  );
}

export default App;