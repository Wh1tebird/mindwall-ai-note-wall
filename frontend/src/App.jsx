import { useEffect, useMemo, useState } from 'react'
import NoteForm from './components/NoteForm.jsx'
import NoteWall from './components/NoteWall.jsx'
import InsightPanel from './components/InsightPanel.jsx'
import { createNote, deleteNote, fetchHealth, fetchNotes, fetchStats, reanalyzeNote, updateNote } from './api.js'

export default function App() {
  const [notes, setNotes] = useState([])
  const [selectedNote, setSelectedNote] = useState(null)
  const [stats, setStats] = useState(null)
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(false)
  const [initializing, setInitializing] = useState(true)
  const [error, setError] = useState('')

  const latestNote = useMemo(() => notes[0] || null, [notes])
  const activeNote = selectedNote ? notes.find((item) => item.id === selectedNote.id) || latestNote : latestNote

  async function refreshAll() {
    const [noteData, statData] = await Promise.all([fetchNotes(), fetchStats()])
    setNotes(noteData)
    setStats(statData)
    if (selectedNote) {
      const stillExists = noteData.find((item) => item.id === selectedNote.id)
      setSelectedNote(stillExists || noteData[0] || null)
    } else {
      setSelectedNote(noteData[0] || null)
    }
  }

  useEffect(() => {
    async function boot() {
      try {
        setInitializing(true)
        const [healthData] = await Promise.all([fetchHealth(), refreshAll()])
        setHealth(healthData)
      } catch (err) {
        setError(err.message || '启动失败，请确认后端服务已启动。')
      } finally {
        setInitializing(false)
      }
    }
    boot()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  async function handleCreate(payload) {
    setError('')
    setLoading(true)
    try {
      const created = await createNote(payload)
      setNotes((prev) => [created, ...prev])
      setSelectedNote(created)
      setStats(await fetchStats())
    } catch (err) {
      setError(err.message || '创建失败')
    } finally {
      setLoading(false)
    }
  }

  async function handleUpdate(id, payload) {
    setError('')
    try {
      const updated = await updateNote(id, payload)
      setNotes((prev) => prev.map((item) => (item.id === id ? updated : item)))
      setSelectedNote(updated)
      setStats(await fetchStats())
    } catch (err) {
      setError(err.message || '更新失败')
    }
  }

  async function handleReanalyze(id) {
    setError('')
    try {
      const updated = await reanalyzeNote(id)
      setNotes((prev) => prev.map((item) => (item.id === id ? updated : item)))
      setSelectedNote(updated)
      setStats(await fetchStats())
    } catch (err) {
      setError(err.message || '重新分析失败')
    }
  }

  async function handleDelete(id) {
    setError('')
    try {
      await deleteNote(id)
      const nextNotes = notes.filter((item) => item.id !== id)
      setNotes(nextNotes)
      if (selectedNote?.id === id) {
        setSelectedNote(nextNotes[0] || null)
      }
      setStats(await fetchStats())
    } catch (err) {
      setError(err.message || '删除失败')
    }
  }

  return (
    <main className="app-shell">
      <header className="hero">
        <div>
          <p className="eyebrow">MindWall · AI Native Demo</p>
          <h1>会读心的便签墙</h1>
          <p className="hero-subtitle">
            写下便签，后端保存到 SQLite；每次新增都会触发 LangGraph 工作流，让 LLM 基于历史便签生成一段温暖、有趣、可行动的反馈。
          </p>
        </div>
        <button className="secondary-button" type="button" onClick={refreshAll} disabled={initializing || loading}>
          刷新墙面
        </button>
      </header>

      {error ? <div className="error-banner">⚠️ {error}</div> : null}
      {initializing ? <div className="loading-line">正在连接后端和读取便签…</div> : null}

      <div className="layout">
        <div className="left-column">
          <NoteForm onSubmit={handleCreate} loading={loading} />
          <div className="tag-cloud panel">
            <p className="eyebrow">最近主题</p>
            <div className="pill-row">
              {(stats?.recent_tags || ['等待第一张便签']).map((tag) => (
                <span className="pill" key={tag}>#{tag}</span>
              ))}
            </div>
          </div>
        </div>

        <NoteWall
          notes={notes}
          selectedNote={activeNote}
          onSelect={setSelectedNote}
          onDelete={handleDelete}
          onUpdate={handleUpdate}
          onReanalyze={handleReanalyze}
        />

        <InsightPanel note={activeNote} stats={stats} health={health} />
      </div>
    </main>
  )
}
