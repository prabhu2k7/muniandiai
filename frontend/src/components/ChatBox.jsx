import React, { useState } from 'react'
import { askQuestion } from '../api.js'

export default function ChatBox() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function handleAsk() {
    setLoading(true); setError(''); setAnswer('')
    try {
      const res = await askQuestion(question)
      setAnswer(res.data.answer || '')
    } catch (e) {
      setError('Failed to get answer. Is backend running?')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="card">
      <h3>Ask a Question</h3>
      <textarea value={question} onChange={e => setQuestion(e.target.value)} placeholder="Ask about your documents..." />
      <div style={{display:'flex', gap:8, alignItems:'center'}}>
        <button onClick={handleAsk} disabled={loading}>{loading ? 'Thinking…' : 'Ask'}</button>
        {error && <span className="error">{error}</span>}
      </div>
      {answer && (
        <div style={{marginTop:12}}>
          <div className="answer">{answer}</div>
        </div>
      )}
    </div>
  )
}
