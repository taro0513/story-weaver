import { useState, useEffect } from 'react'
import useStore from '../store/useStore'
import * as api from '../services/api'
import { toast } from 'react-toastify'
import './StoryView.css'

function StoryView() {
  const { storylines, timeline, fetchTimeline, fetchStorylines } = useStore()
  const [selectedStoryline, setSelectedStoryline] = useState(null)
  const [storyContent, setStoryContent] = useState('')
  const [loading, setLoading] = useState(false)
  const [editing, setEditing] = useState(false)
  const [apiKey, setApiKey] = useState(localStorage.getItem('claude_api_key') || '')

  useEffect(() => {
    fetchTimeline()
    fetchStorylines()
  }, [])

  // 當選擇故事線時載入摘要
  useEffect(() => {
    if (selectedStoryline) {
      loadStorylineSummary(selectedStoryline.id)
    }
  }, [selectedStoryline])

  const loadStorylineSummary = async (storylineId) => {
    try {
      const response = await api.getStorylineSummary(storylineId)
      setStoryContent(response.data.summary || '')
    } catch (error) {
      console.error(error)
      toast.error('載入故事失敗')
    }
  }

  const handleGenerateStory = async () => {
    if (!selectedStoryline) return
    if (!apiKey.trim()) {
      toast.error('請輸入 Claude API Key')
      return
    }

    try {
      setLoading(true)
      localStorage.setItem('claude_api_key', apiKey)

      const response = await api.generateStorylineSummary(
        selectedStoryline.id,
        apiKey
      )
      
      setStoryContent(response.data.summary)
      setEditing(false)
      toast.success('故事生成成功！')
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + error.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSaveStory = async () => {
    if (!selectedStoryline) return

    try {
      await api.updateStorylineSummary(selectedStoryline.id, storyContent)
      toast.success('故事已保存')
      setEditing(false)
    } catch (error) {
      console.error(error)
      toast.error('保存失敗：' + error.message)
    }
  }

  // 獲取故事線的事件數量
  const getEventCount = (storylineId) => {
    return timeline.filter(e => e.storyline_id === storylineId).length
  }

  // 獲取故事線的事件列表
  const getStorylineEvents = (storylineId) => {
    return timeline
      .filter(e => e.storyline_id === storylineId)
      .sort((a, b) => {
        if (a.timestamp && b.timestamp) {
          return new Date(a.timestamp) - new Date(b.timestamp)
        }
        return 0
      })
  }

  return (
    <div className="story-view">
      <div className="story-sidebar">
        <div className="sidebar-header">
          <h2>📚 故事線列表</h2>
          <p className="sidebar-subtitle">選擇故事線查看完整故事</p>
        </div>

        <div className="storyline-list">
          {storylines.map(storyline => (
            <div
              key={storyline.id}
              className={`storyline-card ${selectedStoryline?.id === storyline.id ? 'active' : ''}`}
              onClick={() => setSelectedStoryline(storyline)}
            >
              <div className="storyline-header">
                <div 
                  className="storyline-color" 
                  style={{ background: storyline.color }}
                />
                <h3>{storyline.name}</h3>
              </div>
              <div className="storyline-meta">
                <span className="event-count">
                  📝 {getEventCount(storyline.id)} 個事件
                </span>
              </div>
              {storyline.description && (
                <p className="storyline-description">{storyline.description}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="story-content">
        {selectedStoryline ? (
          <>
            <div className="content-header">
              <div className="header-left">
                <h1>
                  <span 
                    className="storyline-dot" 
                    style={{ background: selectedStoryline.color }}
                  />
                  {selectedStoryline.name}
                </h1>
                {selectedStoryline.description && (
                  <p className="storyline-subtitle">{selectedStoryline.description}</p>
                )}
              </div>
              <div className="header-actions">
                {!editing && storyContent && (
                  <button 
                    className="btn-secondary"
                    onClick={() => setEditing(true)}
                  >
                    ✏️ 編輯故事
                  </button>
                )}
                <button 
                  className="btn-primary"
                  onClick={handleGenerateStory}
                  disabled={loading}
                >
                  {loading ? (
                    <>
                      <span className="spinner"></span>
                      <span>生成中...</span>
                    </>
                  ) : (
                    <>
                      <span>🤖</span>
                      <span>AI 生成故事</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {!apiKey && (
              <div className="api-key-warning">
                <p>⚠️ 請先輸入 API Key 才能使用 AI 生成功能</p>
                <div className="api-key-input">
                  <input
                    type="password"
                    value={apiKey}
                    onChange={(e) => setApiKey(e.target.value)}
                    placeholder="輸入 Claude API Key (sk-ant-...)"
                  />
                  <button 
                    className="btn-primary"
                    onClick={() => {
                      localStorage.setItem('claude_api_key', apiKey)
                      toast.success('API Key 已保存')
                    }}
                  >
                    保存
                  </button>
                </div>
              </div>
            )}

            <div className="story-container">
              {editing ? (
                <div className="story-editor">
                  <textarea
                    value={storyContent}
                    onChange={(e) => setStoryContent(e.target.value)}
                    placeholder="開始編寫你的故事..."
                    className="story-textarea"
                  />
                  <div className="editor-actions">
                    <button 
                      className="btn-secondary"
                      onClick={() => {
                        setEditing(false)
                        loadStorylineSummary(selectedStoryline.id)
                      }}
                    >
                      取消
                    </button>
                    <button 
                      className="btn-primary"
                      onClick={handleSaveStory}
                    >
                      💾 保存故事
                    </button>
                  </div>
                </div>
              ) : storyContent ? (
                <div className="story-display">
                  <div className="story-text">
                    {storyContent.split('\n').map((paragraph, i) => (
                      paragraph.trim() && <p key={i}>{paragraph}</p>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="empty-story">
                  <div className="empty-icon">📖</div>
                  <h3>尚未生成故事</h3>
                  <p>點擊「AI 生成故事」按鈕，根據所有事件生成完整的故事內容</p>
                  <p className="hint">故事將作為未來生成新事件的基準，確保劇情的一致性</p>
                </div>
              )}
            </div>

            <div className="events-timeline">
              <h3>📅 事件時間線 ({getStorylineEvents(selectedStoryline.id).length} 個事件)</h3>
              <div className="timeline-events">
                {getStorylineEvents(selectedStoryline.id).map((event, index) => (
                  <div key={event.event_id} className="timeline-event-card">
                    <div className="event-number">{index + 1}</div>
                    <div className="event-content">
                      <div className="event-header">
                        <h4>{event.title}</h4>
                        <span className="event-timestamp">{event.timestamp}</span>
                      </div>
                      <div className="event-type-badge">{event.event_type}</div>
                      <p className="event-description">{event.description}</p>
                      {event.characters && event.characters.length > 0 && (
                        <div className="event-meta">
                          <span className="meta-label">角色:</span>
                          <span className="meta-value">{event.characters.join(', ')}</span>
                        </div>
                      )}
                      {event.location && (
                        <div className="event-meta">
                          <span className="meta-label">地點:</span>
                          <span className="meta-value">{event.location}</span>
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </>
        ) : (
          <div className="no-selection">
            <div className="no-selection-icon">📚</div>
            <h2>選擇一個故事線</h2>
            <p>從左側列表中選擇故事線，查看完整的故事內容</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default StoryView
