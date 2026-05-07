function Pill({ children }) {
  return <span className="pill">{children}</span>
}

export default function InsightPanel({ note, stats, health }) {
  return (
    <aside className="panel insight-panel">
      <p className="eyebrow">AI 读心反馈</p>
      {!note ? (
        <div className="placeholder">
          <div className="orb">✨</div>
          <h2>选中一张便签</h2>
          <p>这里会展示 AI 基于当前便签和历史便签生成的情绪洞察、行动建议和温柔吐槽。</p>
        </div>
      ) : (
        <div className="insight-content">
          <h2>{note.mood || 'AI 正在观察这张便签'}</h2>

          <div className="pill-row">
            {(note.tags || []).map((tag) => <Pill key={tag}>#{tag}</Pill>)}
          </div>

          <div className="insight-block highlight">
            <span>我读到的模式</span>
            <p>{note.ai_feedback || '这张便签还没有生成反馈。'}</p>
          </div>

          <div className="insight-block">
            <span>下一步小动作</span>
            <p>{note.ai_suggestion || '先写下一步最小动作。'}</p>
          </div>

          <div className="insight-block">
            <span>追问自己</span>
            <p>{note.ai_question || '这件事真正卡在哪里？'}</p>
          </div>

          <div className="comment-box">{note.ai_comment || '你的便签墙正在等待第一条大脑弹幕。'}</div>

          <div className="source-line">
            <span>来源：{note.model_source === 'llm' ? `LLM · ${note.model_name}` : note.model_source === 'fallback' ? '本地 Demo fallback' : '未分析'}</span>
          </div>
        </div>
      )}

      <div className="stats-box">
        <div>
          <strong>{stats?.total_notes ?? 0}</strong>
          <span>总便签</span>
        </div>
        <div>
          <strong>{stats?.latest_mood ? '已捕捉' : '等待中'}</strong>
          <span>最近状态</span>
        </div>
      </div>

      <div className="health-box">
        <span className={`status-dot ${health?.status === 'ok' ? 'ok' : ''}`} />
        <span>{health?.model_provider || 'openai'} / {health?.model_name || 'model'}</span>
      </div>
    </aside>
  )
}
