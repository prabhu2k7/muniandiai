import React, { useState } from 'react'
import FileUploader from './components/FileUploader.jsx'
import ChatBox from './components/ChatBox.jsx'

export default function App() {
  return (
    <div className="container">
      <h1>Muniandiai 🧠</h1>
      <p className="subtitle">Custom RAG app — upload PDFs/TXT and ask questions.</p>
      <FileUploader />
      <ChatBox />
      <footer>Backend: http://localhost:8000 • Frontend: http://localhost:5173</footer>
    </div>
  )
}
