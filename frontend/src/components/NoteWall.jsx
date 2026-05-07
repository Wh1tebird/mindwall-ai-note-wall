import NoteCard from './NoteCard.jsx'

export default function NoteWall({ notes, selectedNote, onSelect, onDelete, onUpdate, onReanalyze }) {
  if (!notes.length) {
    return (
      <section className="wall-empty panel">
        <div className="empty-emoji">🧠</div>
        <h2>墙上还没有便签</h2>
        <p>写下第一条想法后，AI 会结合它生成第一段“读心反馈”。</p>
      </section>
    )
  }

  return (
    <section className="wall-grid">
      {notes.map((note) => (
        <NoteCard
          key={note.id}
          note={note}
          selected={selectedNote?.id === note.id}
          onSelect={onSelect}
          onDelete={onDelete}
          onUpdate={onUpdate}
          onReanalyze={onReanalyze}
        />
      ))}
    </section>
  )
}
