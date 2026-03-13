// frontend/src/components/MessageBubble.jsx

import React from 'react';
import { Bot, User } from 'lucide-react';
import ReactMarkdown from 'react-markdown';

export const MessageBubble = ({ message }) => {
  const isUser = message.role === 'user';
  const isStreaming = message.isStreaming;

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser ? 'bg-blue-600' : 'bg-gray-200'
      }`}>
        {isUser ? <User size={16} className="text-white" /> : <Bot size={16} className="text-gray-600" />}
      </div>

      {/* Message */}
      <div className={`max-w-[80%] rounded-lg p-3 ${
        isUser 
          ? 'bg-blue-600 text-white rounded-br-none' 
          : 'bg-white border shadow-sm rounded-bl-none'
      }`}>
        <div className={`prose ${isUser ? 'prose-invert' : ''} max-w-none`}>
          <ReactMarkdown>
            {message.content || (isStreaming ? '⏳ Thinking...' : '')}
          </ReactMarkdown>
        </div>
        {isStreaming && (
          <span className="inline-block w-2 h-4 bg-blue-400 ml-1 animate-pulse" />
        )}
        <div className={`text-xs mt-1 ${isUser ? 'text-blue-200' : 'text-gray-400'}`}>
          {message.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  );
};
