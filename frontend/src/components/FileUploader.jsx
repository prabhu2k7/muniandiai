import React, { useState, useEffect } from 'react'
import { uploadFile, listDocs } from '../api.js'

export default function FileUploader() {
  const [file, setFile] = useState(null)
  const [status, setStatus] = useState('')
  const [docs, setDocs] = useState([])

  async function refresh() {
    const res = await listDocs()
    setDocs(res.data.documents || [])
  }

  useEffect(() => { refresh() }, [])

  async function handleUpload() {
    if (!file) return
    setStatus('Uploading & indexing...')
    try {
      const res = await uploadFile(file)
      setStatus(res.data.message || 'Indexed')
      setFile(null)
      await refresh()
    } catch (e) {
      setStatus('Upload failed')
    }
  }

  return (
    <div className="card">
      <h3>Upload Document</h3>
      <input type="file" accept=".pdf,.txt" onChange={e => setFile(e.target.files[0])} />
      <div style={{display:'flex', gap:8}}>
        <button onClick={handleUpload}>Upload & Index</button>
        <span className="status">{status}</span>
      </div>

      <h4 style={{marginTop:16}}>Indexed Documents</h4>
      <ul>
        {docs.map(d => (
          <li key={d.doc_id}>{d.source} — {d.chunks} chunks</li>
        ))}
        {!docs.length && <li>None yet.</li>}
      </ul>
    </div>
  )
}
