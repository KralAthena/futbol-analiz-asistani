import React, { useState } from "react";
import axios from "axios";

type Message = {
  role: "user" | "assistant";
  content: string;
};

export const App: React.FC = () => {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    const trimmed = question.trim();
    if (!trimmed) return;

    const userMessage: Message = { role: "user", content: trimmed };
    setMessages(prev => [...prev, userMessage]);
    setQuestion("");
    setError(null);
    setLoading(true);

    try {
      const response = await axios.post("/api/ask", { question: trimmed });
      const answer: string = response.data.answer ?? "Cevap alınamadı.";
      const assistantMessage: Message = { role: "assistant", content: answer };
      setMessages(prev => [...prev, assistantMessage]);
    } catch (err) {
      setError("Sunucuya bağlanırken bir hata oluştu.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-root">
      <header className="app-header">
        <h1>Futbol Analiz Asistanı</h1>
        <p>Ligler ve takımlar hakkında sorular sor, veriden cevap al.</p>
      </header>

      <main className="app-main">
        <section className="chat-panel">
          <div className="messages">
            {messages.map((msg, index) => (
              <div
                key={index}
                className={`message-bubble ${msg.role === "user" ? "user" : "assistant"}`}
              >
                {msg.content}
              </div>
            ))}
            {loading && <div className="message-bubble assistant">Analiz ediliyor...</div>}
          </div>

          <form className="input-row" onSubmit={handleSubmit}>
            <input
              type="text"
              value={question}
              onChange={e => setQuestion(e.target.value)}
              placeholder="Örneğin: Bu sezon Süper Lig'de en çok gol atan takım kim?"
            />
            <button type="submit" disabled={loading}>
              Sor
            </button>
          </form>
          {error && <div className="error-banner">{error}</div>}
        </section>
      </main>
    </div>
  );
};

