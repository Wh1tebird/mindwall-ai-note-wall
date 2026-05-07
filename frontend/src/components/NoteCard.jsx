import { useState } from 'react'

function formatTime(value) {
  if (!value) return ''
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export default function NoteCard({ note, selected, onSelect, onDelete, onUpdate, onReanalyze }) {
  const [editing, setEditing] = useState(false)
  const [draft, setDraft] = useState(note.content)
  const [busy, setBusy] = useState(false)

  async function handleSave() {
    const value = draft.trim()
    if (!value || value === note.content) {
      setEditing(false)
      setDraft(note.content)
      return
    }
    setBusy(true)
    try {
      await onUpdate(note.id, { content: value, color: note.color, reanalyze: true })
      setEditing(false)
    } finally {
      setBusy(false)
    }
  }

  async function handleReanalyze(event) {
    event.stopPropagation()
    setBusy(true)
    try {
      await onReanalyze(note.id)
    } finally {
      setBusy(false)
    }
  }

  async function handleDelete(event) {
    event.stopPropagation()
    const ok = window.confirm('确定删除这张便签吗？')
    if (!ok) return
    setBusy(true)
    try {
      await onDelete(note.id)
    } finally {
      setBusy(false)
    }
  }

  return (
    <article className={`note-card ${note.color || 'yellow'} ${selected ? 'selected' : ''}`} onClick={() => onSelect(note)}>
      <div className="note-pin" />
      {editing ? (
        <div className="edit-area" onClick={(event) => event.stopPropagation()}>
          <textarea value={draft} onChange={(event) => setDraft(event.target.value)} />
          <div className="card-actions">
            <button type="button" onClick={handleSave} disabled={busy}>保存并重读</button>
            <button type="button" className="ghost" onClick={() => { setEditing(false); setDraft(note.content) }} disabled={busy}>取消</button>
          </div>
        </div>
      ) : (
        <>
          <p className="note-content">{note.content}</p>
          <div className="note-tags">
            {(note.tags || []).slice(0, 3).map((tag) => (
              <span key={tag}>#{tag}</span>
            ))}
          </div>
          <div className="note-footer">
            <span>{formatTime(note.created_at)}</span>
            <span>{note.model_source === 'llm' ? 'LLM' : note.model_source === 'fallback' ? 'Demo' : '待分析'}</span>
          </div>
          <div className="card-actions compact" onClick={(event) => event.stopPropagation()}>
            <button type="button" onClick={() => setEditing(true)} disabled={busy}>编辑</button>
            <button type="button" onClick={handleReanalyze} disabled={busy}>重读</button>
            <button type="button" className="danger" onClick={handleDelete} disabled={busy}>删除</button>
          </div>
        </>
      )}
    </article>
  )
}
