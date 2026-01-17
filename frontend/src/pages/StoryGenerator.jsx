import React, { useState, useEffect, useMemo } from 'react'
import { toast } from 'react-toastify'
import useStore from '../store/useStore'
import { generatePrompt, callClaude } from '../services/api'
import './StoryGenerator.css'

function StoryGenerator() {
  const { worldState, timeline, facts, stats, storylines, fetchWorldState, fetchTimeline, fetchFacts, fetchStats, fetchStorylines } = useStore()
  const { addTimelineEvent } = useStore()
  
  const [apiKey, setApiKey] = useState(localStorage.getItem('claude_api_key') || '')
  const [request, setRequest] = useState('')
  const [generating, setGenerating] = useState(false)
  const [generatedContent, setGeneratedContent] = useState('')
  
  // 新增的选择项
  const [selectedStoryline, setSelectedStoryline] = useState('')
  const [selectedCharacters, setSelectedCharacters] = useState([])
  const [selectedTags, setSelectedTags] = useState([])
  const [selectedLocations, setSelectedLocations] = useState([])
  const [selectedEventType, setSelectedEventType] = useState('')
  const [customKeywords, setCustomKeywords] = useState('')
  
  // 新增项输入
  const [newCharacter, setNewCharacter] = useState('')
  const [newTag, setNewTag] = useState('')
  const [newLocation, setNewLocation] = useState('')
  const [newStoryline, setNewStoryline] = useState('')
  const [newEventType, setNewEventType] = useState('')
  
  // 编辑弹窗
  const [showEditModal, setShowEditModal] = useState(false)
  const [editingEvent, setEditingEvent] = useState(null)

  useEffect(() => {
    fetchWorldState()
    fetchTimeline()
    fetchFacts()
    fetchStats()
    fetchStorylines()
  }, [])

  useEffect(() => {
    fetchWorldState()
    fetchTimeline()
    fetchFacts()
    fetchStats()
  }, [])

  // 提取所有唯一的角色、标签、事件类型
  const allCharacters = useMemo(() => {
    const chars = new Set()
    timeline.forEach(event => {
      if (event.characters && Array.isArray(event.characters)) {
        event.characters.forEach(char => chars.add(char))
      }
    })
    return Array.from(chars).sort()
  }, [timeline])

  const allTags = useMemo(() => {
    const tags = new Set()
    timeline.forEach(event => {
      if (event.tags && Array.isArray(event.tags)) {
        event.tags.forEach(tag => tags.add(tag))
      }
    })
    return Array.from(tags).sort()
  }, [timeline])

  const eventTypes = useMemo(() => {
    const types = new Set()
    timeline.forEach(event => {
      if (event.event_type) types.add(event.event_type)
    })
    return Array.from(types).sort()
  }, [timeline])

  const allLocations = useMemo(() => {
    const locations = new Set()
    timeline.forEach(event => {
      if (event.location) locations.add(event.location)
    })
    return Array.from(locations).sort()
  }, [timeline])

  // 事件类型分布
  const eventTypeDistribution = useMemo(() => {
    const distribution = {}
    timeline.forEach(event => {
      const type = event.event_type || '未分类'
      distribution[type] = (distribution[type] || 0) + 1
    })
    return distribution
  }, [timeline])

  // 切换选择
  const toggleSelection = (item, selectedArray, setSelectedArray) => {
    if (selectedArray.includes(item)) {
      setSelectedArray(selectedArray.filter(i => i !== item))
    } else {
      setSelectedArray([...selectedArray, item])
    }
  }

  // 添加新项
  const addNewCharacter = () => {
    if (newCharacter.trim() && !allCharacters.includes(newCharacter.trim())) {
      setSelectedCharacters([...selectedCharacters, newCharacter.trim()])
      setNewCharacter('')
      toast.success(`已添加角色：${newCharacter.trim()}`)
    }
  }

  const addNewTag = () => {
    if (newTag.trim() && !allTags.includes(newTag.trim())) {
      setSelectedTags([...selectedTags, newTag.trim()])
      setNewTag('')
      toast.success(`已添加標籤：${newTag.trim()}`)
    }
  }

  const addNewLocation = () => {
    if (newLocation.trim() && !allLocations.includes(newLocation.trim())) {
      setSelectedLocations([...selectedLocations, newLocation.trim()])
      setNewLocation('')
      toast.success(`已添加地點：${newLocation.trim()}`)
    }
  }

  const addNewStoryline = () => {
    if (newStoryline.trim()) {
      setSelectedStoryline(newStoryline.trim())
      setNewStoryline('')
      toast.success(`已設定故事線：${newStoryline.trim()}`)
    }
  }

  const addNewEventType = () => {
    if (newEventType.trim()) {
      setSelectedEventType(newEventType.trim())
      setNewEventType('')
      toast.success(`已設定事件類型：${newEventType.trim()}`)
    }
  }

  const handleGenerate = async () => {
    if (!apiKey.trim()) {
      toast.error('請輸入 Claude API Key')
      return
    }
    if (!request.trim()) {
      toast.error('請輸入生成需求')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      // 构建增强的请求描述
      let enhancedRequest = request

      if (selectedStoryline) {
        enhancedRequest += `\n\n故事線：${selectedStoryline}`
      }
      if (selectedCharacters.length > 0) {
        enhancedRequest += `\n參與角色：${selectedCharacters.join(', ')}`
      }
      if (selectedTags.length > 0) {
        enhancedRequest += `\n標籤：${selectedTags.join(', ')}`
      }
      if (selectedLocations.length > 0) {
        enhancedRequest += `\n地點：${selectedLocations.join(', ')}`
      }
      if (selectedEventType) {
        enhancedRequest += `\n事件類型：${selectedEventType}`
      }
      if (customKeywords.trim()) {
        enhancedRequest += `\n關鍵字：${customKeywords}`
      }

      // 生成提示詞
      const promptResponse = await generatePrompt(enhancedRequest, 'generate')
      const prompt = promptResponse.data.prompt

      // 調用 Claude
      const response = await callClaude(apiKey, prompt)
      const content = response.data.content[0].text
      
      setGeneratedContent(content)

      // 嘗試解析 JSON 並显示编辑窗口
      try {
        const jsonMatch = content.match(/\{[\s\S]*\}/)
        if (jsonMatch) {
          const eventData = JSON.parse(jsonMatch[0])
          
          // 如果选择了故事线，添加到事件数据中
          if (selectedStoryline && !eventData.storyline) {
            eventData.storyline = selectedStoryline
          }
          
          // 添加选择的数据
          if (selectedCharacters.length > 0 && !eventData.characters) {
            eventData.characters = selectedCharacters
          }
          if (selectedTags.length > 0 && !eventData.tags) {
            eventData.tags = selectedTags
          }
          if (selectedLocations.length > 0 && !eventData.location) {
            eventData.location = selectedLocations[0]
          }
          if (selectedEventType && !eventData.event_type) {
            eventData.event_type = selectedEventType
          }
          
          // 显示编辑弹窗
          setEditingEvent(eventData)
          setShowEditModal(true)
          toast.success('故事生成成功！請檢查並調整')
        } else {
          toast.success('故事生成成功！')
        }
      } catch (e) {
        console.log('無法自動解析事件', e)
        toast.success('故事生成成功！')
      }

    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + error.message)
    } finally {
      setGenerating(false)
    }
  }

  const handleSaveEvent = async () => {
    try {
      await addTimelineEvent(editingEvent)
      toast.success('事件已添加到時間線')
      setShowEditModal(false)
      setEditingEvent(null)
      setRequest('')
      setGeneratedContent('')
      
      // 刷新数据
      await fetchTimeline()
      await fetchStats()
    } catch (error) {
      toast.error('保存失敗：' + error.message)
    }
  }

  const handleCancelEdit = () => {
    setShowEditModal(false)
    setEditingEvent(null)
  }

  const updateEventField = (field, value) => {
    setEditingEvent({
      ...editingEvent,
      [field]: value
    })
  }

  const handleArrayInput = (field, value) => {
    const items = value.split(',').map(item => item.trim()).filter(item => item)
    updateEventField(field, items)
  }

  return (
    <div className="story-generator">
      <div className="page-header">
        <h1 className="page-title orbitron">
          <span>📝</span>
          故事生成器
        </h1>
        <p className="page-subtitle">使用 AI 創建精彩的 Minecraft 故事事件</p>
      </div>

      <div className="generator-layout">
        {/* 左側：世界狀態 & 時間線 */}
        <div className="generator-sidebar">
          <section className="info-section">
            <h2 className="section-header">🌍 世界狀態</h2>
            {worldState ? (
              <div className="info-content">
                <div className="info-item">
                  <span className="info-label">世界：</span>
                  <span className="info-value">{worldState.world_name}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">紀元：</span>
                  <span className="info-value">{worldState.current_era}</span>
                </div>
                <div className="info-item">
                  <span className="info-label">勢力：</span>
                  <span className="info-value">{worldState.active_factions?.length || 0}</span>
                </div>
              </div>
            ) : (
              <div className="empty-state">未初始化</div>
            )}
          </section>

          <section className="info-section">
            <h2 className="section-header">� 事件類型分布</h2>
            <div className="distribution-list">
              {Object.keys(eventTypeDistribution).length > 0 ? (
                Object.entries(eventTypeDistribution)
                  .sort((a, b) => b[1] - a[1])
                  .map(([type, count]) => (
                    <div key={type} className="distribution-item">
                      <div className="distribution-header">
                        <span className="distribution-type">{type}</span>
                        <span className="distribution-count">{count}</span>
                      </div>
                      <div className="distribution-bar">
                        <div 
                          className="distribution-fill"
                          style={{ 
                            width: `${(count / timeline.length) * 100}%`
                          }}
                        />
                      </div>
                    </div>
                  ))
              ) : (
                <div className="empty-state">尚無數據</div>
              )}
            </div>
          </section>

          <section className="info-section">
            <h2 className="section-header">📚 已確立事實</h2>
            <div className="facts-list">
              {facts && facts.length > 0 ? (
                facts.map((fact, i) => (
                  <div key={i} className="fact-item">• {fact}</div>
                ))
              ) : (
                <div className="empty-state">尚無事實</div>
              )}
            </div>
          </section>

          <section className="info-section">
            <h2 className="section-header">⏰ 最近事件</h2>
            <div className="timeline-list">
              {timeline && timeline.length > 0 ? (
                timeline.slice(-5).reverse().map((event) => (
                  <div key={event.event_id} className="timeline-item">
                    <div className="timeline-header">
                      <span className="timeline-id mono">{event.event_id}</span>
                      <span className="timeline-type">{event.event_type}</span>
                    </div>
                    <div className="timeline-title">{event.title}</div>
                    <div className="timeline-time">{event.timestamp}</div>
                  </div>
                ))
              ) : (
                <div className="empty-state">尚無事件</div>
              )}
            </div>
          </section>
        </div>

        {/* 右側：生成區域 */}
        <div className="generator-main">
          <section className="generate-section">
            <h2 className="section-header">🤖 AI 生成配置</h2>
            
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

            {/* 故事线选择 */}
            <div className="form-group">
              <label className="form-label">🎭 故事線</label>
              <select
                className="form-select"
                value={selectedStoryline}
                onChange={(e) => setSelectedStoryline(e.target.value)}
              >
                <option value="">-- 選擇故事線 --</option>
                {storylines && storylines.map((sl) => (
                  <option key={sl.id || sl.name} value={sl.name}>
                    {sl.name}
                  </option>
                ))}
              </select>
              <div className="add-new-section">
                <input
                  type="text"
                  className="form-input-small"
                  value={newStoryline}
                  onChange={(e) => setNewStoryline(e.target.value)}
                  placeholder="或創建新故事線..."
                  onKeyPress={(e) => e.key === 'Enter' && addNewStoryline()}
                />
                <button 
                  type="button"
                  className="btn-add-small"
                  onClick={addNewStoryline}
                  disabled={!newStoryline.trim()}
                >
                  ➕ 新增
                </button>
              </div>
            </div>

            {/* 事件类型选择 */}
            <div className="form-group">
              <label className="form-label">📌 事件類型</label>
              <select
                className="form-select"
                value={selectedEventType}
                onChange={(e) => setSelectedEventType(e.target.value)}
              >
                <option value="">-- 選擇事件類型 --</option>
                {eventTypes.map((type) => (
                  <option key={type} value={type}>{type}</option>
                ))}
              </select>
              <div className="add-new-section">
                <input
                  type="text"
                  className="form-input-small"
                  value={newEventType}
                  onChange={(e) => setNewEventType(e.target.value)}
                  placeholder="或創建新事件類型..."
                  onKeyPress={(e) => e.key === 'Enter' && addNewEventType()}
                />
                <button 
                  type="button"
                  className="btn-add-small"
                  onClick={addNewEventType}
                  disabled={!newEventType.trim()}
                >
                  ➕ 新增
                </button>
              </div>
            </div>

            {/* 角色选择 */}
            <div className="form-group">
              <label className="form-label">👥 參與角色</label>
              <div className="tag-selection">
                {allCharacters.length > 0 ? (
                  allCharacters.map((char) => (
                    <button
                      key={char}
                      type="button"
                      className={`tag-button ${selectedCharacters.includes(char) ? 'selected' : ''}`}
                      onClick={() => toggleSelection(char, selectedCharacters, setSelectedCharacters)}
                    >
                      {char}
                    </button>
                  ))
                ) : (
                  <div className="empty-state-small">尚無角色數據</div>
                )}
              </div>
              <div className="add-new-section">
                <input
                  type="text"
                  className="form-input-small"
                  value={newCharacter}
                  onChange={(e) => setNewCharacter(e.target.value)}
                  placeholder="新增角色..."
                  onKeyPress={(e) => e.key === 'Enter' && addNewCharacter()}
                />
                <button 
                  type="button"
                  className="btn-add-small"
                  onClick={addNewCharacter}
                  disabled={!newCharacter.trim()}
                >
                  ➕ 新增
                </button>
              </div>
              {selectedCharacters.length > 0 && (
                <div className="selected-info">
                  已選擇：{selectedCharacters.join(', ')}
                </div>
              )}
            </div>

            {/* 标签选择 */}
            <div className="form-group">
              <label className="form-label">🏷️ 標籤</label>
              <div className="tag-selection">
                {allTags.length > 0 ? (
                  allTags.map((tag) => (
                    <button
                      key={tag}
                      type="button"
                      className={`tag-button ${selectedTags.includes(tag) ? 'selected' : ''}`}
                      onClick={() => toggleSelection(tag, selectedTags, setSelectedTags)}
                    >
                      {tag}
                    </button>
                  ))
                ) : (
                  <div className="empty-state-small">尚無標籤數據</div>
                )}
              </div>
              <div className="add-new-section">
                <input
                  type="text"
                  className="form-input-small"
                  value={newTag}
                  onChange={(e) => setNewTag(e.target.value)}
                  placeholder="新增標籤..."
                  onKeyPress={(e) => e.key === 'Enter' && addNewTag()}
                />
                <button 
                  type="button"
                  className="btn-add-small"
                  onClick={addNewTag}
                  disabled={!newTag.trim()}
                >
                  ➕ 新增
                </button>
              </div>
              {selectedTags.length > 0 && (
                <div className="selected-info">
                  已選擇：{selectedTags.join(', ')}
                </div>
              )}
            </div>

            {/* 地点选择 */}
            <div className="form-group">
              <label className="form-label">📍 地點</label>
              <div className="tag-selection">
                {allLocations.length > 0 ? (
                  allLocations.map((loc) => (
                    <button
                      key={loc}
                      type="button"
                      className={`tag-button ${selectedLocations.includes(loc) ? 'selected' : ''}`}
                      onClick={() => toggleSelection(loc, selectedLocations, setSelectedLocations)}
                    >
                      {loc}
                    </button>
                  ))
                ) : (
                  <div className="empty-state-small">尚無地點數據</div>
                )}
              </div>
              <div className="add-new-section">
                <input
                  type="text"
                  className="form-input-small"
                  value={newLocation}
                  onChange={(e) => setNewLocation(e.target.value)}
                  placeholder="新增地點..."
                  onKeyPress={(e) => e.key === 'Enter' && addNewLocation()}
                />
                <button 
                  type="button"
                  className="btn-add-small"
                  onClick={addNewLocation}
                  disabled={!newLocation.trim()}
                >
                  ➕ 新增
                </button>
              </div>
              {selectedLocations.length > 0 && (
                <div className="selected-info">
                  已選擇：{selectedLocations.join(', ')}
                </div>
              )}
            </div>

            {/* 自定义关键字 */}
            <div className="form-group">
              <label className="form-label">🔑 自定義關鍵字</label>
              <input
                type="text"
                className="form-input"
                value={customKeywords}
                onChange={(e) => setCustomKeywords(e.target.value)}
                placeholder="輸入關鍵字，用逗號分隔..."
              />
            </div>

            <div className="form-group">
              <label className="form-label">✍️ 生成需求</label>
              <textarea
                className="form-textarea"
                value={request}
                onChange={(e) => setRequest(e.target.value)}
                placeholder="描述你想要生成的故事事件..."
                rows={4}
              />
            </div>

            <button 
              className="btn-primary btn-large"
              onClick={handleGenerate}
              disabled={generating}
            >
              {generating ? (
                <>
                  <span className="animate-pulse">⚡</span>
                  <span>生成中...</span>
                </>
              ) : (
                <>
                  <span>✨</span>
                  <span>生成故事</span>
                </>
              )}
            </button>
          </section>

          {generatedContent && (
            <section className="result-section">
              <h2 className="section-header">📄 生成結果</h2>
              <div className="result-content">
                <pre>{generatedContent}</pre>
              </div>
            </section>
          )}
        </div>
      </div>

      {/* 编辑弹窗 */}
      {showEditModal && editingEvent && (
        <div className="modal-overlay" onClick={handleCancelEdit}>
          <div className="modal-content" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h2>🎨 調整生成的事件</h2>
              <button className="modal-close" onClick={handleCancelEdit}>✕</button>
            </div>
            
            <div className="modal-body">
              <div className="form-group">
                <label className="form-label">事件 ID</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.event_id || ''}
                  onChange={(e) => updateEventField('event_id', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">標題</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.title || ''}
                  onChange={(e) => updateEventField('title', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">故事線</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.storyline || ''}
                  onChange={(e) => updateEventField('storyline', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">時間戳記</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.timestamp || ''}
                  onChange={(e) => updateEventField('timestamp', e.target.value)}
                  placeholder="年-月-日 時:分"
                />
              </div>

              <div className="form-group">
                <label className="form-label">事件類型</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.event_type || ''}
                  onChange={(e) => updateEventField('event_type', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">描述</label>
                <textarea
                  className="form-textarea"
                  value={editingEvent.description || ''}
                  onChange={(e) => updateEventField('description', e.target.value)}
                  rows={4}
                />
              </div>

              <div className="form-group">
                <label className="form-label">參與角色（逗號分隔）</label>
                <input
                  type="text"
                  className="form-input"
                  value={Array.isArray(editingEvent.characters) ? editingEvent.characters.join(', ') : ''}
                  onChange={(e) => handleArrayInput('characters', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">地點</label>
                <input
                  type="text"
                  className="form-input"
                  value={editingEvent.location || ''}
                  onChange={(e) => updateEventField('location', e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">標籤（逗號分隔）</label>
                <input
                  type="text"
                  className="form-input"
                  value={Array.isArray(editingEvent.tags) ? editingEvent.tags.join(', ') : ''}
                  onChange={(e) => handleArrayInput('tags', e.target.value)}
                />
              </div>
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={handleCancelEdit}>
                取消
              </button>
              <button className="btn-primary" onClick={handleSaveEvent}>
                💾 保存到時間線
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default StoryGenerator
