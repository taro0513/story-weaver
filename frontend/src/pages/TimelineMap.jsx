import React, { useState, useCallback, useEffect } from 'react'
import ReactFlow, {
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
} from 'react-flow-renderer'
import { toast } from 'react-toastify'
import useStore from '../store/useStore'
import EventNode from '../components/Timeline/EventNode'
import EventModal from '../components/Timeline/EventModal'
import './TimelineMap.css'

const nodeTypes = {
  eventNode: EventNode,
}

function TimelineMap() {
  const store = useStore()
  const { timeline, storylines, connections, fetchTimelineMap, saveTimelineMap, updateEvent, deleteEvent, addTimelineEvent } = store
  const [nodes, setNodes, onNodesChange] = useNodesState([])
  const [edges, setEdges, onEdgesChange] = useEdgesState([])
  const [selectedEvent, setSelectedEvent] = useState(null)
  const [showModal, setShowModal] = useState(false)
  const [autoSave, setAutoSave] = useState(true)
  
  // 新增：选择事件用于故事连贯性增强
  const [selectedEvents, setSelectedEvents] = useState([])
  const [showEnhanceModal, setShowEnhanceModal] = useState(false)
  const [enhancing, setEnhancing] = useState(false)
  const [apiKey, setApiKey] = useState(localStorage.getItem('claude_api_key') || '')
  
  // 新增：故事线摘要管理
  const [showSummaryPanel, setShowSummaryPanel] = useState(false)
  const [selectedStorylineForSummary, setSelectedStorylineForSummary] = useState(null)
  const [summaryText, setSummaryText] = useState('')
  const [generatingSummary, setGeneratingSummary] = useState(false)
  const [editingSummary, setEditingSummary] = useState(false)

  useEffect(() => {
    loadData()
  }, [])

  useEffect(() => {
    // 轉換事件為節點
    const newNodes = timeline.map(event => ({
      id: event.event_id,
      type: 'eventNode',
      position: event.position || { x: 100, y: 100 },
      data: {
        event,
        storyline: storylines.find(s => s.id === event.storyline_id),
        selected: selectedEvents.includes(event.event_id),
        onEdit: () => {
          setSelectedEvent(event)
          setShowModal(true)
        },
        onDelete: () => handleDeleteEvent(event.event_id),
        onSelect: () => handleSelectEvent(event.event_id),
      },
    }))
    setNodes(newNodes)

    // 轉換連接為邊
    const newEdges = connections.map(conn => ({
      id: `e${conn.from}-${conn.to}`,
      source: conn.from,
      target: conn.to,
      animated: true,
      style: { stroke: '#58a6ff' },
    }))
    setEdges(newEdges)
  }, [timeline, storylines, connections, selectedEvents])

  const loadData = async () => {
    try {
      await fetchTimelineMap()
      toast.success('數據已載入')
    } catch (error) {
      toast.error('載入失敗')
    }
  }

  const handleSave = async () => {
    try {
      // 更新事件位置
      nodes.forEach(node => {
        updateEvent(node.id, { position: node.position })
      })
      await saveTimelineMap()
      toast.success('保存成功')
    } catch (error) {
      toast.error('保存失敗')
    }
  }

  const handleDeleteEvent = async (eventId) => {
    if (window.confirm('確定要刪除此事件嗎？')) {
      try {
        await deleteEvent(eventId)
        toast.success('事件已刪除')
        // 从选择列表中移除
        setSelectedEvents(selectedEvents.filter(id => id !== eventId))
      } catch (error) {
        toast.error('刪除失敗：' + error.message)
      }
    }
  }

  const handleSelectEvent = (eventId) => {
    if (selectedEvents.includes(eventId)) {
      setSelectedEvents(selectedEvents.filter(id => id !== eventId))
    } else {
      setSelectedEvents([...selectedEvents, eventId])
    }
  }

  const handleClearSelection = () => {
    setSelectedEvents([])
  }

  const handleShowEnhance = () => {
    if (selectedEvents.length < 2) {
      toast.warning('請至少選擇 2 個事件')
      return
    }
    setShowEnhanceModal(true)
  }

  const handleEnhanceStory = async () => {
    if (!apiKey.trim()) {
      toast.error('請輸入 Claude API Key')
      return
    }

    try {
      setEnhancing(true)
      localStorage.setItem('claude_api_key', apiKey)

      // 获取选中的事件并按时间排序
      const selected = timeline
        .filter(e => selectedEvents.includes(e.event_id))
        .sort((a, b) => {
          if (a.timestamp && b.timestamp) {
            return new Date(a.timestamp) - new Date(b.timestamp)
          }
          return 0
        })

      // 构建提示词
      const prompt = buildEnhancePrompt(selected)

      // 调用 Claude API
      const response = await fetch('/api/claude', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          api_key: apiKey,
          prompt: prompt
        })
      })

      const result = await response.json()
      const content = result.content[0].text

      // 解析生成的事件
      const newEvents = parseGeneratedEvents(content)

      // 添加新事件
      for (const event of newEvents) {
        await addTimelineEvent(event)
      }

      toast.success(`已生成 ${newEvents.length} 個連接事件！`)
      setShowEnhanceModal(false)
      setSelectedEvents([])

      // 重新加载数据
      await loadData()

    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + error.message)
    } finally {
      setEnhancing(false)
    }
  }

  const buildEnhancePrompt = (events) => {
    const eventsDescription = events.map((e, i) => 
      `事件 ${i + 1}: ${e.title}\n` +
      `時間: ${e.timestamp || '未知'}\n` +
      `類型: ${e.event_type || '未知'}\n` +
      `描述: ${e.description || '無'}\n` +
      `角色: ${e.characters?.join(', ') || '無'}\n` +
      `地點: ${e.location || '無'}`
    ).join('\n\n')

    return `你是一個專業的 Minecraft 故事編寫助手。

我有以下幾個故事事件，它們按時間順序排列，但之間缺少連接：

${eventsDescription}

請幫我生成 1-3 個過渡事件，讓這些事件之間的連接更加自然和合理。
每個過渡事件應該：
1. 填補事件之間的時間或情節空白
2. 保持角色動機和行為的連貫性
3. 確保世界觀的一致性
4. 推動故事情節發展

請以 JSON 數組格式返回新事件，每個事件包含：
{
  "event_id": "唯一ID",
  "title": "事件標題",
  "timestamp": "時間戳記",
  "event_type": "事件類型",
  "description": "詳細描述",
  "characters": ["角色列表"],
  "location": "地點",
  "tags": ["標籤"],
  "storyline": "故事線"
}

只返回 JSON 數組，不要其他說明文字。`
  }

  // 新增：故事线摘要管理函数
  const handleViewSummary = async (storyline) => {
    setSelectedStorylineForSummary(storyline)
    setShowSummaryPanel(true)
    setEditingSummary(false)
    
    try {
      const api = await import('../services/api')
      const response = await api.getStorylineSummary(storyline.id)
      setSummaryText(response.data.summary || '')
    } catch (error) {
      console.error(error)
      toast.error('載入摘要失敗')
    }
  }

  const handleGenerateSummary = async () => {
    if (!apiKey.trim()) {
      toast.error('請輸入 Claude API Key')
      return
    }

    try {
      setGeneratingSummary(true)
      const api = await import('../services/api')
      
      const response = await api.generateStorylineSummary(
        selectedStorylineForSummary.id,
        apiKey
      )
      
      setSummaryText(response.data.summary)
      setEditingSummary(false)
      toast.success('摘要生成成功！')
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + error.message)
    } finally {
      setGeneratingSummary(false)
    }
  }

  const handleSaveSummary = async () => {
    try {
      const api = await import('../services/api')
      await api.updateStorylineSummary(
        selectedStorylineForSummary.id,
        summaryText
      )
      toast.success('摘要已保存')
      setEditingSummary(false)
    } catch (error) {
      console.error(error)
      toast.error('保存失敗：' + error.message)
    }
  }

  const parseGeneratedEvents = (content) => {

    try {
      // 尝试提取 JSON 数组
      const jsonMatch = content.match(/\[[\s\S]*\]/)
      if (jsonMatch) {
        const events = JSON.parse(jsonMatch[0])
        return Array.isArray(events) ? events : [events]
      }

      // 如果没有找到数组，尝试找单个 JSON 对象
      const objectMatch = content.match(/\{[\s\S]*\}/)
      if (objectMatch) {
        const event = JSON.parse(objectMatch[0])
        return [event]
      }

      return []
    } catch (e) {
      console.error('解析生成的事件失敗', e)
      return []
    }
  }

  const onConnect = useCallback(
    (params) => {
      setEdges((eds) => addEdge({ ...params, animated: true }, eds))
      // 保存连接
      if (autoSave) {
        setTimeout(() => saveTimelineMap(), 500)
      }
    },
    [setEdges, autoSave, saveTimelineMap]
  )

  const onNodeDragStop = useCallback(
    (event, node) => {
      if (autoSave) {
        updateEvent(node.id, { position: node.position })
        // 延遲保存
        setTimeout(() => saveTimelineMap(), 1000)
      }
    },
    [autoSave, updateEvent, saveTimelineMap]
  )

  return (
    <div className="timeline-map">
      <div className="map-header">
        <div className="header-left">
          <h1 className="page-title orbitron">
            <span>🗺️</span>
            時間線地圖
          </h1>
          <p className="page-subtitle">可視化編輯故事事件關係</p>
        </div>
        <div className="header-right">
          {selectedEvents.length > 0 && (
            <>
              <span className="selection-count">
                已選擇 {selectedEvents.length} 個事件
              </span>
              <button className="btn-secondary" onClick={handleClearSelection}>
                清除選擇
              </button>
              <button className="btn-enhance" onClick={handleShowEnhance}>
                ✨ 增強故事連貫性
              </button>
            </>
          )}
          <label className="auto-save-toggle">
            <input
              type="checkbox"
              checked={autoSave}
              onChange={(e) => setAutoSave(e.target.checked)}
            />
            <span>自動保存</span>
          </label>
          <button className="btn-secondary" onClick={loadData}>
            🔄 重新載入
          </button>
          <button className="btn-primary" onClick={handleSave}>
            💾 保存
          </button>
        </div>
      </div>

      <div className="map-container">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeDragStop={onNodeDragStop}
          nodeTypes={nodeTypes}
          fitView
        >
          <Controls />
          <MiniMap />
          <Background variant="dots" gap={12} size={1} />
        </ReactFlow>
      </div>

      {showModal && selectedEvent && (
        <EventModal
          event={selectedEvent}
          storylines={storylines}
          onClose={() => {
            setShowModal(false)
            setSelectedEvent(null)
          }}
          onSave={async (data) => {
            try {
              await updateEvent(selectedEvent.event_id, data)
              toast.success('事件已更新')
              setShowModal(false)
              setSelectedEvent(null)
              if (autoSave) {
                setTimeout(() => saveTimelineMap(), 500)
              }
              // 重新加载以确保数据同步
              await loadData()
            } catch (error) {
              toast.error('更新失敗：' + error.message)
            }
          }}
        />
      )}

      {/* 故事增强弹窗 */}
      {showEnhanceModal && (
        <div className="modal-overlay" onClick={() => setShowEnhanceModal(false)}>
          <div className="modal-content enhance-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>✨ 增強故事連貫性</h2>
              <button className="modal-close" onClick={() => setShowEnhanceModal(false)}>✕</button>
            </div>
            
            <div className="modal-body">
              <div className="enhance-info">
                <p>已選擇 <strong>{selectedEvents.length}</strong> 個事件</p>
                <p>AI 將分析這些事件並生成 1-3 個連接事件，讓故事更加連貫自然。</p>
              </div>

              <div className="selected-events-preview">
                <h4>選中的事件（按時間排序）：</h4>
                <div className="events-list">
                  {timeline
                    .filter(e => selectedEvents.includes(e.event_id))
                    .sort((a, b) => {
                      if (a.timestamp && b.timestamp) {
                        return new Date(a.timestamp) - new Date(b.timestamp)
                      }
                      return 0
                    })
                    .map((event, index) => (
                      <div key={event.event_id} className="event-preview-item">
                        <span className="event-number">{index + 1}</span>
                        <div className="event-info">
                          <div className="event-title">{event.title}</div>
                          <div className="event-meta">
                            {event.timestamp && <span>⏰ {event.timestamp}</span>}
                            {event.event_type && <span>📌 {event.event_type}</span>}
                          </div>
                        </div>
                      </div>
                    ))}
                </div>
              </div>

              <div className="form-group">
                <label className="form-label">Claude API Key</label>
                <input
                  type="password"
                  className="form-input"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-ant-..."
                />
              </div>
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={() => setShowEnhanceModal(false)}>
                取消
              </button>
              <button 
                className="btn-primary" 
                onClick={handleEnhanceStory}
                disabled={enhancing || !apiKey.trim()}
              >
                {enhancing ? (
                  <>
                    <span className="animate-pulse">⚡</span>
                    <span>生成中...</span>
                  </>
                ) : (
                  <>
                    <span>✨</span>
                    <span>生成連接事件</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* 故事線摘要面板 */}
      {showSummaryPanel && selectedStorylineForSummary && (
        <div className="modal-overlay">
          <div className="modal-container" style={{ maxWidth: '800px' }}>
            <div className="modal-header">
              <h2>📖 {selectedStorylineForSummary.name} - 故事摘要</h2>
              <button 
                className="close-button" 
                onClick={() => setShowSummaryPanel(false)}
              >
                ×
              </button>
            </div>

            <div className="modal-body" style={{ maxHeight: '60vh', overflowY: 'auto' }}>
              <div className="form-group">
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
                  <label style={{ marginBottom: 0 }}>故事摘要（作為 LLM 生成的基準）</label>
                  <div style={{ display: 'flex', gap: '10px' }}>
                    {!editingSummary && (
                      <button 
                        className="btn-secondary"
                        onClick={() => setEditingSummary(true)}
                        style={{ padding: '5px 15px', fontSize: '14px' }}
                      >
                        ✏️ 編輯
                      </button>
                    )}
                    <button 
                      className="btn-primary"
                      onClick={handleGenerateSummary}
                      disabled={generatingSummary || !apiKey.trim()}
                      style={{ padding: '5px 15px', fontSize: '14px' }}
                    >
                      {generatingSummary ? '⏳ 生成中...' : '🤖 AI 生成'}
                    </button>
                  </div>
                </div>

                {editingSummary ? (
                  <textarea
                    value={summaryText}
                    onChange={(e) => setSummaryText(e.target.value)}
                    placeholder="輸入或編輯故事摘要..."
                    style={{
                      width: '100%',
                      minHeight: '300px',
                      padding: '15px',
                      borderRadius: '8px',
                      border: '1px solid #ddd',
                      fontSize: '14px',
                      fontFamily: 'inherit',
                      resize: 'vertical'
                    }}
                  />
                ) : (
                  <div 
                    style={{
                      padding: '15px',
                      backgroundColor: '#f8f9fa',
                      borderRadius: '8px',
                      border: '1px solid #e9ecef',
                      minHeight: '300px',
                      whiteSpace: 'pre-wrap',
                      fontSize: '14px',
                      lineHeight: '1.6'
                    }}
                  >
                    {summaryText || '尚無摘要，請點擊「AI 生成」按鈕生成摘要'}
                  </div>
                )}
              </div>

              {!apiKey && (
                <div style={{ 
                  marginTop: '15px', 
                  padding: '10px', 
                  backgroundColor: '#fff3cd', 
                  borderRadius: '5px',
                  fontSize: '14px',
                  color: '#856404'
                }}>
                  ⚠️ 請先在下方輸入 API Key 才能使用 AI 生成功能
                </div>
              )}

              <div className="form-group" style={{ marginTop: '15px' }}>
                <label>Claude API Key</label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => {
                    setApiKey(e.target.value)
                    localStorage.setItem('claude_api_key', e.target.value)
                  }}
                  placeholder="sk-ant-..."
                  style={{ width: '100%' }}
                />
              </div>
            </div>

            <div className="modal-footer">
              <button 
                className="btn-secondary" 
                onClick={() => setShowSummaryPanel(false)}
              >
                關閉
              </button>
              {editingSummary && (
                <>
                  <button 
                    className="btn-secondary" 
                    onClick={() => setEditingSummary(false)}
                  >
                    取消編輯
                  </button>
                  <button 
                    className="btn-primary" 
                    onClick={handleSaveSummary}
                  >
                    💾 保存摘要
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      <div className="map-legend">
        <h4>故事線</h4>
        <div className="legend-items">
          {storylines.map(storyline => (
            <div key={storyline.id} className="legend-item">
              <div 
                className="legend-color" 
                style={{ background: storyline.color }}
              />
              <span>{storyline.name}</span>
              <button
                className="btn-icon"
                onClick={() => handleViewSummary(storyline)}
                title="查看故事摘要"
                style={{
                  marginLeft: 'auto',
                  padding: '2px 8px',
                  fontSize: '16px',
                  background: 'transparent',
                  border: 'none',
                  cursor: 'pointer',
                  opacity: 0.7,
                  transition: 'opacity 0.2s'
                }}
                onMouseEnter={(e) => e.target.style.opacity = 1}
                onMouseLeave={(e) => e.target.style.opacity = 0.7}
              >
                📖
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default TimelineMap
