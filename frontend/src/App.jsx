// frontend/src/App.jsx

import React from 'react';
import { ChatWidget } from './components/ChatWidget';
import './App.css';

function App() {
  return (
    <div className="min-h-screen bg-gray-100">
      <ChatWidget />
    </div>
  );
}

export default App;
