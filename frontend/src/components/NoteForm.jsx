import { useState } from 'react'

const suggestions = [
  '明天要交项目，但我还没开始写 README',
  '今天脑子很乱，想先做一个最小版本',
  '突然想到一个产品点子：让便签自己总结我最近在想什么',
]

const colors = ['yellow', 'pink', 'blue', 'green', 'purple', 'orange']

export default function NoteForm({ onSubmit, loading }) {
  const [content, setContent] = useState('')
  const [color, setColor] = useState('yellow')

  async function handleSubmit(event) {
    event.preventDefault()
    const value = content.trim()
    if (!value || loading) return
    await onSubmit({ content: value, color })
    setContent('')
    setColor('yellow')
  }

  return (
    <section className="panel note-form-panel">
      <div className="section-title-row">
        <div>
          <p className="eyebrow">写一张便签</p>
          <h2>把脑子里的弹幕贴出来</h2>
        </div>
        <span className="spark">✦</span>
      </div>

      <form onSubmit={handleSubmit}>
        <textarea
          value={content}
          onChange={(event) => setContent(event.target.value)}
          placeholder="写下任务、想法、情绪、灵感……AI 会结合历史便签给你一段读心反馈。"
          maxLength={1200}
        />

        <div className="form-meta">
          <div className="color-picker" aria-label="选择便签颜色">
            {colors.map((item) => (
              <button
                type="button"
                key={item}
                className={`color-dot ${item} ${color === item ? 'active' : ''}`}
                onClick={() => setColor(item)}
                aria-label={`选择 ${item}`}
              />
            ))}
          </div>
          <span className="counter">{content.length}/1200</span>
        </div>

        <button className="primary-button" type="submit" disabled={loading || !content.trim()}>
          {loading ? 'AI 正在读心…' : '贴到墙上并触发 AI'}
        </button>
      </form>

      <div className="suggestions">
        <p>试试这些：</p>
        {suggestions.map((item) => (
          <button key={item} type="button" onClick={() => setContent(item)}>
            {item}
          </button>
        ))}
      </div>
    </section>
  )
}
