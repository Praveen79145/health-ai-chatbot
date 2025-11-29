import React, { useState, useEffect, useRef } from "react";
import { sendMessage } from "../services/api";

type ChatMessage = {
  from: "user" | "bot";
  text: string;
};

const ChatWindow: React.FC = () => {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [language, setLanguage] = useState("en");
  const [listening, setListening] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userText = input.trim();
    setMessages((prev) => [...prev, { from: "user", text: userText }]);
    setInput("");
    setLoading(true);

    try {
      const res = await sendMessage(userText, language);
      setMessages((prev) => [
        ...prev,
        { from: "bot", text: res.reply ?? res.answer ?? "No reply" },
      ]);
    } catch (err) {
      console.error(err);
      setMessages((prev) => [
        ...prev,
        {
          from: "bot",
          text: "Sorry, something went wrong while contacting the health assistant.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter") {
      handleSend();
    }
  };

  // 🎙️ Voice input
  const startVoiceInput = () => {
    const SpeechRecognition =
      (window as any).SpeechRecognition ||
      (window as any).webkitSpeechRecognition;

    if (!SpeechRecognition) {
      alert("Speech recognition is not supported in this browser.");
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = language === "hi" ? "hi-IN" : "en-US";
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => setListening(true);
    recognition.onend = () => setListening(false);

    recognition.onresult = (event: any) => {
      const transcript = event.results[0][0].transcript;
      setInput((prev) => (prev ? prev + " " + transcript : transcript));
    };

    recognition.onerror = (event: any) => {
      console.error("Speech recognition error", event.error);
      setListening(false);
    };

    recognition.start();
  };

  return (
    <div className="chat-root">
      <div className="chat-header">
        <h2>Health AI Chatbot</h2>
        <p className="chat-subtitle">
          Ask about symptoms, diseases, prevention & vaccination.
        </p>
        <div className="chat-controls">
          <label>
            Language:{" "}
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
            </select>
          </label>
          <button
            type="button"
            className={listening ? "voice-btn listening" : "voice-btn"}
            onClick={startVoiceInput}
          >
            {listening ? "Listening..." : "🎙️ Voice"}
          </button>
        </div>
      </div>

      <div className="chat-window">
        {messages.map((m, i) => (
          <div
            key={i}
            className={
              m.from === "user" ? "message-row user" : "message-row bot"
            }
          >
            <div className="message-bubble">
              <div className="message-sender">
                {m.from === "user" ? "You" : "Health Bot"}
              </div>
              <div className="message-text">{m.text}</div>
            </div>
          </div>
        ))}

        {loading && (
          <div className="message-row bot">
            <div className="message-bubble typing">
              <div className="message-sender">Health Bot</div>
              <div className="typing-dots">
                <span>.</span>
                <span>.</span>
                <span>.</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="chat-input-row">
        <input
          className="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type your health question here..."
        />
        <button className="send-btn" type="button" onClick={handleSend}>
          Send
        </button>
      </div>

      <p className="disclaimer">
        ⚠️ This chatbot is for general public health information only and does
        not replace a doctor. In case of emergency, contact local emergency
        services immediately.
      </p>
    </div>
  );
};

export default ChatWindow;
