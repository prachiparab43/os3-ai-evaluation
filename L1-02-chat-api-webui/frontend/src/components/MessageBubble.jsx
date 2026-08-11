import ReactMarkdown from "react-markdown";

function MessageBubble({ role, content }) {
  return (
    <div className={`message ${role}`}>
      <div className="message-role">
        {role === "user" ? "You" : "Assistant"}
      </div>

      <div className="message-content">
        {role === "assistant" ? (
          <ReactMarkdown>{content}</ReactMarkdown>
        ) : (
          content
        )}
      </div>
    </div>
  );
}

export default MessageBubble;