// src/services/openRouterService.ts

interface ChatResponse {
  response: string;
  conversation_id: string;
  todo_id?: string;
}

class OpenRouterService {
  private apiKey: string;
  private baseUrl: string = 'https://openrouter.ai/api/v1';

  constructor() {
    this.apiKey = process.env.REACT_APP_OPENROUTER_API_KEY || process.env.NEXT_PUBLIC_OPENROUTER_API_KEY || '';
  }

  async sendMessage(message: string, conversationId?: string): Promise<ChatResponse> {
    if (!this.apiKey) {
      throw new Error('OpenRouter API key is not configured');
    }

    // In a real implementation, we would call the backend API which would then use OpenRouter
    // For this implementation, we'll call the backend API
    try {
      // First try to call the backend API
      // Use the same base URL approach as the main API service
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api';
      const response = await fetch(`${apiUrl}/v1/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${localStorage.getItem('token') || ''}`
        },
        body: JSON.stringify({
          message: message,
          conversation_id: conversationId
        })
      });

      if (response.ok) {
        const data = await response.json();
        return {
          response: data.response,
          conversation_id: data.conversation_id,
          todo_id: data.todo_id
        };
      } else {
        // If backend call fails, fall back to direct OpenRouter call
        console.warn('Backend API failed, falling back to OpenRouter');
        return this.callOpenRouterDirectly(message, conversationId);
      }
    } catch (error) {
      console.error('Error calling backend API:', error);
      // Fall back to direct OpenRouter call
      return this.callOpenRouterDirectly(message, conversationId);
    }
  }

  private async callOpenRouterDirectly(message: string, conversationId?: string): Promise<ChatResponse> {
    if (!this.apiKey) {
      throw new Error('OpenRouter API key is not configured');
    }

    // For the fallback, we'll simulate a todo management conversation
    // In a real implementation, we would need to integrate with the actual todo system
    const systemMessage = "You are a helpful assistant that helps users manage their todos. Respond to their requests about creating, viewing, updating, or deleting todos. If they ask about specific todos, acknowledge that you can't access their actual todo list in this fallback mode but can provide general guidance.";

    const requestBody = {
      model: process.env.NEXT_PUBLIC_OPENROUTER_MODEL || "openai/gpt-3.5-turbo",
      messages: [
        { role: "system", content: systemMessage },
        { role: "user", content: message }
      ],
      temperature: 0.7
    };

    const response = await fetch(`${this.baseUrl}/chat/completions`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(requestBody)
    });

    if (!response.ok) {
      throw new Error(`OpenRouter API error: ${response.statusText}`);
    }

    const data = await response.json();
    const aiResponse = data.choices[0]?.message?.content || "I'm sorry, I couldn't process that request.";

    // Return the conversation ID as is, since the backend will generate a proper one
    // when the conversation continues in the backend
    return {
      response: aiResponse,
      conversation_id: conversationId || "" // Backend will create a new conversation
    };
  }
}

export const openRouterService = new OpenRouterService();