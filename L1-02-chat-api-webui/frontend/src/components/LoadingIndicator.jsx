function LoadingIndicator() {
  return (
    <div className="message assistant">
      <div className="message-role">Assistant</div>

      <div className="message-content typing">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  );
}

export default LoadingIndicator;