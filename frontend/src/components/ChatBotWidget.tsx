// src/components/ChatBotWidget.tsx
import React, { useState, useRef, useEffect } from 'react';
import { openRouterService } from '../services/openRouterService';
import styles from './ChatBotWidget.module.css';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const ChatBotWidget: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [inputMessage, setInputMessage] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Scroll to bottom of messages
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const toggleChat = () => {
    setIsOpen(!isOpen);
  };

  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setInputMessage(e.target.value);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!inputMessage.trim()) return;

    // Add user message to UI immediately
    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: inputMessage,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      // Call the OpenRouter service
      const response = await openRouterService.sendMessage(inputMessage, conversationId || undefined);

      // Update conversation ID if it's a new conversation
      if (response.conversation_id && !conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add AI response to messages
      const aiMessage: Message = {
        id: `ai-${Date.now()}`,
        role: 'assistant',
        content: response.response || 'Sorry, I could not process your request.',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error sending message:', error);

      // Add error message to UI
      const errorMessage: Message = {
        id: `error-${Date.now()}`,
        role: 'assistant',
        content: 'Sorry, there was an error processing your request. Please try again.',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles["chatbot-container"]}>
      {/* Chat Window */}
      {isOpen && (
        <div className={styles["chat-window"]}>
          <div className={styles["chat-header"]}>
            <h3>Todo Assistant</h3>
            <button onClick={toggleChat} className={styles["close-btn"]}>×</button>
          </div>

          <div className={styles["chat-messages"]}>
            {messages.length === 0 ? (
              <div className={styles["welcome-message"]}>
                <p>Hello! I'm your AI assistant for managing todos.</p>
                <p>You can say things like:</p>
                <ul>
                  <li>"Create a todo to buy groceries"</li>
                  <li>"Show me my todos"</li>
                  <li>"Mark the first todo as complete"</li>
                  <li>"Delete the meeting todo"</li>
                </ul>
              </div>
            ) : (
              messages.map((msg) => (
                <div
                  key={msg.id}
                  className={`${styles["message"]} ${msg.role === 'user' ? styles["user-message"] : styles["ai-message"]}`}
                >
                  <div className={styles["message-content"]}>{msg.content}</div>
                  <div className={styles["message-timestamp"]}>
                    {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              ))
            )}
            {isLoading && (
              <div className={`${styles["message"]} ${styles["ai-message"]}`}>
                <div className={styles["message-content"]}>
                  <div className={styles["typing-indicator"]}>
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <form onSubmit={handleSubmit} className={styles["chat-input-form"]}>
            <input
              type="text"
              value={inputMessage}
              onChange={handleInputChange}
              placeholder="Type your message..."
              disabled={isLoading}
              className={styles["chat-input"]}
            />
            <button type="submit" disabled={isLoading || !inputMessage.trim()} className={styles["send-button"]}>
              Send
            </button>
          </form>
        </div>
      )}

      {/* Floating Button */}
      {!isOpen && (
        <button onClick={toggleChat} className={styles["chat-float-button"]}>
          💬
        </button>
      )}
    </div>
  );
};

export default ChatBotWidget;