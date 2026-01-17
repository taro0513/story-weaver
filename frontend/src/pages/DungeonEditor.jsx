import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'
import * as api from '../services/api'
import './DungeonEditor.css'

function DungeonEditor() {
  const navigate = useNavigate()
  const [dungeons, setDungeons] = useState([])
  const [events, setEvents] = useState([])
  const [storylines, setStorylines] = useState([])
  const [selectedDungeon, setSelectedDungeon] = useState(null)
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [showGenerateModal, setShowGenerateModal] = useState(false)
  const [showReparseModal, setShowReparseModal] = useState(false)
  const [aiResponses, setAIResponses] = useState([])
  const [apiKey, setApiKey] = useState(localStorage.getItem('claude_api_key') || '')
  const [generating, setGenerating] = useState(false)
  const [reparsing, setReparsing] = useState(false)
  const [loadingDetail, setLoadingDetail] = useState(false)
  const [generateConfig, setGenerateConfig] = useState({
    monsters: 10,
    npcs: 3,
    items: 15,
    quests: 3,
    includeBoss: true
  })

  // 新副本表單
  const [newDungeon, setNewDungeon] = useState({
    name: '',
    description: '',
    difficulty: '普通',
    recommended_level: '',
    base_event_id: '',
    base_storyline_id: ''
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [dungeonsRes, timelineRes, storylinesRes] = await Promise.all([
        api.getDungeons(),
        api.getTimeline(),
        api.getTimelineMap()
      ])
      setDungeons(dungeonsRes.data || [])
      setEvents(timelineRes.data || [])
      setStorylines(storylinesRes.data.storylines || [])
    } catch (error) {
      console.error(error)
      toast.error('載入數據失敗')
    }
  }

  const handleSelectDungeon = async (dungeon) => {
    try {
      setLoadingDetail(true)
      // Load full dungeon details with monsters, npcs, items
      const response = await api.getDungeon(dungeon.id)
      setSelectedDungeon(response.data)
    } catch (error) {
      console.error(error)
      toast.error('載入副本詳情失敗')
    } finally {
      setLoadingDetail(false)
    }
  }

  const handleCreateDungeon = async () => {
    if (!newDungeon.name) {
      toast.error('請輸入副本名稱')
      return
    }

    try {
      const dungeonData = {
        ...newDungeon,
        id: `dungeon_${Date.now()}`
      }
      await api.createDungeon(dungeonData)
      toast.success('副本創建成功！')
      setShowCreateModal(false)
      setNewDungeon({
        name: '',
        description: '',
        difficulty: '普通',
        recommended_level: '',
        base_event_id: '',
        base_storyline_id: ''
      })
      loadData()
    } catch (error) {
      console.error(error)
      toast.error('創建失敗：' + error.message)
    }
  }

  const handleGenerateAll = async () => {
    if (!selectedDungeon) {
      toast.error('請先選擇一個副本')
      return
    }

    if (!apiKey.trim()) {
      toast.error('請輸入 Claude API Key')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      await api.generateDungeonContent(selectedDungeon.id, apiKey)
      
      toast.success('副本內容生成成功！')
      setShowGenerateModal(false)
      loadData()
      if (selectedDungeon) {
        handleSelectDungeon(selectedDungeon)
      }
    } catch (error) {
      console.error(error)
      const errorMsg = error.response?.data?.detail || error.message
      if (errorMsg.includes('Raw response saved to')) {
        toast.error('生成失敗，但內容已保存。可以稍後重新解析。')
      } else {
        toast.error('生成失敗：' + errorMsg)
      }
    } finally {
      setGenerating(false)
    }
  }

  const handleGenerateMonsters = async () => {
    if (!selectedDungeon || !apiKey.trim()) {
      toast.error('請輸入 API Key')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      const response = await api.generateMonsters(
        selectedDungeon.id, 
        apiKey, 
        generateConfig.monsters,
        generateConfig.includeBoss
      )
      
      toast.success(response.data.message)
      handleSelectDungeon(selectedDungeon)
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + (error.response?.data?.detail || error.message))
    } finally {
      setGenerating(false)
    }
  }

  const handleGenerateNPCs = async () => {
    if (!selectedDungeon || !apiKey.trim()) {
      toast.error('請輸入 API Key')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      const response = await api.generateNPCs(selectedDungeon.id, apiKey, generateConfig.npcs)
      
      toast.success(response.data.message)
      handleSelectDungeon(selectedDungeon)
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + (error.response?.data?.detail || error.message))
    } finally {
      setGenerating(false)
    }
  }

  const handleGenerateItems = async () => {
    if (!selectedDungeon || !apiKey.trim()) {
      toast.error('請輸入 API Key')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      const response = await api.generateItems(selectedDungeon.id, apiKey, generateConfig.items)
      
      toast.success(response.data.message)
      handleSelectDungeon(selectedDungeon)
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + (error.response?.data?.detail || error.message))
    } finally {
      setGenerating(false)
    }
  }

  const handleGenerateQuests = async () => {
    if (!selectedDungeon || !apiKey.trim()) {
      toast.error('請輸入 API Key')
      return
    }

    try {
      setGenerating(true)
      localStorage.setItem('claude_api_key', apiKey)

      const response = await api.generateQuests(selectedDungeon.id, apiKey, generateConfig.quests)
      
      toast.success(response.data.message)
      handleSelectDungeon(selectedDungeon)
    } catch (error) {
      console.error(error)
      toast.error('生成失敗：' + (error.response?.data?.detail || error.message))
    } finally {
      setGenerating(false)
    }
  }

  const loadAIResponses = async (dungeonId) => {
    try {
      const response = await api.getAIResponses(dungeonId)
      setAIResponses(response.data.files || [])
      setShowReparseModal(true)
    } catch (error) {
      console.error(error)
      toast.error('載入 AI 回應失敗')
    }
  }

  const handleDeleteQuest = async (questId, e) => {
    e.stopPropagation()
    if (!window.confirm('確定要刪除這個任務嗎？')) {
      return
    }

    try {
      await api.deleteQuest(questId)
      toast.success('任務已刪除')
      handleSelectDungeon(selectedDungeon)
    } catch (error) {
      console.error(error)
      toast.error('刪除失敗：' + (error.response?.data?.detail || error.message))
    }
  }

  const handleExportToMinecraft = async (dungeonId) => {
    try {
      const response = await fetch(`http://localhost:3000/api/dungeons/${dungeonId}/export-minecraft`, {
        method: 'GET',
      })
      
      if (!response.ok) {
        throw new Error('導出失敗')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${dungeonId}_minecraft_config.zip`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      toast.success('Minecraft 配置文件已下載！')
    } catch (error) {
      console.error(error)
      toast.error('導出失敗：' + error.message)
    }
  }

  const handleReparse = async (filePath) => {
    if (!selectedDungeon) return

    try {
      setReparsing(true)
      await api.reparseAIResponse(selectedDungeon.id, filePath)
      toast.success('重新解析成功！')
      setShowReparseModal(false)
      loadData()
    } catch (error) {
      console.error(error)
      toast.error('重新解析失敗：' + (error.response?.data?.detail || error.message))
    } finally {
      setReparsing(false)
    }
  }

  const handleDeleteDungeon = async (dungeonId) => {
    if (!confirm('確定要刪除這個副本嗎？所有相關的怪物、NPC 和物品也會被刪除。')) {
      return
    }

    try {
      await api.deleteDungeon(dungeonId)
      toast.success('副本已刪除')
      setSelectedDungeon(null)
      loadData()
    } catch (error) {
      console.error(error)
      toast.error('刪除失敗：' + error.message)
    }
  }

  return (
    <div className="dungeon-editor">
      <div className="editor-header">
        <h1>⚔️ Minecraft 副本編輯器</h1>
        <div className="header-actions">
          <button className="btn-primary" onClick={() => setShowCreateModal(true)}>
            ➕ 創建新副本
          </button>
        </div>
      </div>

      <div className="editor-content">
        {/* 副本列表 */}
        <div className="dungeon-list-section">
          <h2>📋 副本列表</h2>
          <div className="dungeon-list">
            {dungeons.length === 0 ? (
              <div className="empty-state">
                <p>暫無副本</p>
                <p className="hint">點擊「創建新副本」開始</p>
              </div>
            ) : (
              dungeons.map(dungeon => (
                <div
                  key={dungeon.id}
                  className={`dungeon-card ${selectedDungeon?.id === dungeon.id ? 'active' : ''}`}
                  onClick={() => handleSelectDungeon(dungeon)}
                >
                  <div className="dungeon-card-header">
                    <h3>{dungeon.name}</h3>
                    <span className={`difficulty-badge ${dungeon.difficulty}`}>
                      {dungeon.difficulty}
                    </span>
                  </div>
                  {dungeon.description && (
                    <p className="dungeon-description">{dungeon.description}</p>
                  )}
                  {dungeon.recommended_level && (
                    <p className="recommended-level">推薦等級: {dungeon.recommended_level}</p>
                  )}
                </div>
              ))
            )}
          </div>
        </div>

        {/* 副本詳情 */}
        <div className="dungeon-detail-section">
          {selectedDungeon ? (
            <>
              <div className="detail-header">
                <h2>{selectedDungeon.name}</h2>
                <div className="detail-actions">
                  <button
                    className="btn-primary"
                    onClick={() => setShowGenerateModal(true)}
                  >
                    🤖 AI 生成內容
                  </button>
                  <button
                    className="btn-info"
                    onClick={() => loadAIResponses(selectedDungeon.id)}
                  >
                    🔄 重新解析
                  </button>
                  <button
                    className="btn-success"
                    onClick={() => handleExportToMinecraft(selectedDungeon.id)}
                  >
                    📦 導出到 Minecraft
                  </button>
                  <button
                    className="btn-secondary"
                    onClick={() => navigate(`/dungeon/${selectedDungeon.id}/edit`)}
                  >
                    ✏️ 編輯詳情
                  </button>
                  <button
                    className="btn-danger"
                    onClick={() => handleDeleteDungeon(selectedDungeon.id)}
                  >
                    🗑️ 刪除
                  </button>
                </div>
              </div>

              <div className="dungeon-info">
                <div className="info-section">
                  <h3>📖 副本資訊</h3>
                  <div className="info-grid">
                    <div className="info-item">
                      <span className="label">難度：</span>
                      <span className="value">{selectedDungeon.difficulty}</span>
                    </div>
                    <div className="info-item">
                      <span className="label">推薦等級：</span>
                      <span className="value">{selectedDungeon.recommended_level || '未設定'}</span>
                    </div>
                    {selectedDungeon.base_event_id && (
                      <div className="info-item full-width">
                        <span className="label">基準事件：</span>
                        <span className="value">
                          {events.find(e => e.event_id === selectedDungeon.base_event_id)?.title || selectedDungeon.base_event_id}
                        </span>
                      </div>
                    )}
                  </div>
                  {selectedDungeon.description && (
                    <div className="info-description">
                      <strong>描述：</strong>
                      <p>{selectedDungeon.description}</p>
                    </div>
                  )}
                  {selectedDungeon.story && (
                    <div className="info-story">
                      <strong>背景故事：</strong>
                      <p>{selectedDungeon.story}</p>
                    </div>
                  )}
                </div>

                <div className="content-stats">
                  <div className="stat-card">
                    <div className="stat-icon">👹</div>
                    <div className="stat-info">
                      <div className="stat-value">{selectedDungeon.monsters?.length || 0}</div>
                      <div className="stat-label">怪物</div>
                    </div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon">🧙</div>
                    <div className="stat-info">
                      <div className="stat-value">{selectedDungeon.npcs?.length || 0}</div>
                      <div className="stat-label">NPC</div>
                    </div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon">⚔️</div>
                    <div className="stat-info">
                      <div className="stat-value">{selectedDungeon.items?.length || 0}</div>
                      <div className="stat-label">物品</div>
                    </div>
                  </div>
                  <div className="stat-card">
                    <div className="stat-icon">📜</div>
                    <div className="stat-info">
                      <div className="stat-value">{selectedDungeon.quests?.length || 0}</div>
                      <div className="stat-label">任務</div>
                    </div>
                  </div>
                </div>

                {/* 怪物列表 */}
                {selectedDungeon.monsters && selectedDungeon.monsters.length > 0 && (
                  <div className="content-section">
                    <h3>👹 怪物</h3>
                    <div className="entity-list">
                      {selectedDungeon.monsters.map((monster) => (
                        <div key={monster.id} className="entity-card" onClick={() => navigate(`/monster/${monster.id}`)}>
                          <div className="entity-header">
                            <span className="entity-name">{monster.name}</span>
                            <span className={`entity-badge type-${monster.type}`}>{monster.type}</span>
                          </div>
                          <div className="entity-stats">
                            <span>❤️ {monster.health}</span>
                            <span>⚔️ {monster.attack}</span>
                            <span>🛡️ {monster.defense}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* NPC列表 */}
                {selectedDungeon.npcs && selectedDungeon.npcs.length > 0 && (
                  <div className="content-section">
                    <h3>🧙 NPC</h3>
                    <div className="entity-list">
                      {selectedDungeon.npcs.map((npc) => (
                        <div key={npc.id} className="entity-card" onClick={() => navigate(`/npc/${npc.id}`)}>
                          <div className="entity-header">
                            <span className="entity-name">{npc.name}</span>
                            <span className="entity-role">{npc.role}</span>
                          </div>
                          {npc.location && (
                            <div className="entity-location">📍 {npc.location}</div>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 物品列表 */}
                {selectedDungeon.items && selectedDungeon.items.length > 0 && (
                  <div className="content-section">
                    <h3>⚔️ 物品</h3>
                    <div className="entity-list">
                      {selectedDungeon.items.map((item) => (
                        <div key={item.id} className="entity-card" onClick={() => navigate(`/item/${item.id}`)}>
                          <div className="entity-header">
                            <span className="entity-name">{item.name}</span>
                            <span className={`entity-badge rarity-${item.rarity}`}>{item.rarity}</span>
                          </div>
                          <div className="entity-type">{item.type}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* 任務列表 */}
                {selectedDungeon.quests && selectedDungeon.quests.length > 0 && (
                  <div className="content-section">
                    <h3>📜 任務</h3>
                    <div className="entity-list">
                      {selectedDungeon.quests.map((quest) => (
                        <div key={quest.id} className="entity-card quest-card">
                          <div className="entity-header">
                            <span className="entity-name">{quest.title}</span>
                            <div className="entity-actions">
                              <span className={`entity-badge type-${quest.type}`}>{quest.type}</span>
                              <button
                                className="btn-icon btn-danger"
                                onClick={(e) => handleDeleteQuest(quest.id, e)}
                                title="刪除任務"
                              >
                                🗑️
                              </button>
                            </div>
                          </div>
                          {quest.description && (
                            <div className="entity-description">{quest.description}</div>
                          )}
                          <div className="quest-info">
                            {quest.objectives && quest.objectives.length > 0 && (
                              <div className="quest-objectives">
                                <strong>目標：</strong>
                                {quest.objectives.map((obj, idx) => (
                                  <span key={idx} className="objective-tag">
                                    {obj.description || obj.type}
                                  </span>
                                ))}
                              </div>
                            )}
                            {quest.rewards && quest.rewards.length > 0 && (
                              <div className="quest-rewards">
                                <strong>獎勵：</strong>
                                {quest.rewards.map((reward, idx) => (
                                  <span key={idx} className="reward-tag">
                                    {reward.type}: {reward.amount || reward.item_name}
                                  </span>
                                ))}
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </>
          ) : (
            <div className="no-selection">
              <div className="no-selection-icon">⚔️</div>
              <h2>選擇一個副本</h2>
              <p>從左側列表中選擇副本，查看和編輯詳情</p>
            </div>
          )}
        </div>
      </div>

      {/* 創建副本彈窗 */}
      {showCreateModal && (
        <div className="modal-overlay">
          <div className="modal-container">
            <div className="modal-header">
              <h2>創建新副本</h2>
              <button className="close-button" onClick={() => setShowCreateModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="form-group">
                <label>副本名稱 *</label>
                <input
                  type="text"
                  value={newDungeon.name}
                  onChange={(e) => setNewDungeon({ ...newDungeon, name: e.target.value })}
                  placeholder="例如：暗影要塞"
                />
              </div>

              <div className="form-group">
                <label>描述</label>
                <textarea
                  value={newDungeon.description}
                  onChange={(e) => setNewDungeon({ ...newDungeon, description: e.target.value })}
                  placeholder="副本簡短描述..."
                  rows="3"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label>難度</label>
                  <select
                    value={newDungeon.difficulty}
                    onChange={(e) => setNewDungeon({ ...newDungeon, difficulty: e.target.value })}
                  >
                    <option value="簡單">簡單</option>
                    <option value="普通">普通</option>
                    <option value="困難">困難</option>
                    <option value="地獄">地獄</option>
                  </select>
                </div>

                <div className="form-group">
                  <label>推薦等級</label>
                  <input
                    type="text"
                    value={newDungeon.recommended_level}
                    onChange={(e) => setNewDungeon({ ...newDungeon, recommended_level: e.target.value })}
                    placeholder="例如：20-25"
                  />
                </div>
              </div>

              <div className="form-group">
                <label>基準事件（可選）</label>
                <select
                  value={newDungeon.base_event_id}
                  onChange={(e) => setNewDungeon({ ...newDungeon, base_event_id: e.target.value })}
                >
                  <option value="">選擇事件...</option>
                  {events.map(event => (
                    <option key={event.event_id} value={event.event_id}>
                      {event.title}
                    </option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>基準故事線（可選）</label>
                <select
                  value={newDungeon.base_storyline_id}
                  onChange={(e) => setNewDungeon({ ...newDungeon, base_storyline_id: e.target.value })}
                >
                  <option value="">選擇故事線...</option>
                  {storylines.map(storyline => (
                    <option key={storyline.id} value={storyline.id}>
                      {storyline.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={() => setShowCreateModal(false)}>
                取消
              </button>
              <button className="btn-primary" onClick={handleCreateDungeon}>
                創建副本
              </button>
            </div>
          </div>
        </div>
      )}

      {/* AI 生成內容彈窗 */}
      {showGenerateModal && (
        <div className="modal-overlay">
          <div className="modal-container large">
            <div className="modal-header">
              <h2>🤖 AI 生成副本內容</h2>
              <button className="close-button" onClick={() => setShowGenerateModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <div className="form-group">
                <label>Claude API Key</label>
                <input
                  type="password"
                  value={apiKey}
                  onChange={(e) => setApiKey(e.target.value)}
                  placeholder="sk-ant-..."
                />
              </div>

              <div className="generate-sections">
                {/* 怪物生成 */}
                <div className="generate-section">
                  <div className="section-header">
                    <h3>👹 生成怪物</h3>
                    <button
                      className="btn-primary btn-sm"
                      onClick={handleGenerateMonsters}
                      disabled={generating || !apiKey.trim()}
                    >
                      {generating ? '生成中...' : '生成'}
                    </button>
                  </div>
                  <div className="section-config">
                    <div className="config-item">
                      <label>數量：</label>
                      <input
                        type="number"
                        min="1"
                        max="20"
                        value={generateConfig.monsters}
                        onChange={(e) => setGenerateConfig({...generateConfig, monsters: parseInt(e.target.value)})}
                        style={{width: '80px'}}
                      />
                    </div>
                    <div className="config-item">
                      <label>
                        <input
                          type="checkbox"
                          checked={generateConfig.includeBoss}
                          onChange={(e) => setGenerateConfig({...generateConfig, includeBoss: e.target.checked})}
                        />
                        包含 Boss
                      </label>
                    </div>
                  </div>
                  <p className="hint">建議：8-12 個（含小怪、菁英怪、Boss）</p>
                </div>

                {/* NPC 生成 */}
                <div className="generate-section">
                  <div className="section-header">
                    <h3>🧙 生成 NPC</h3>
                    <button
                      className="btn-primary btn-sm"
                      onClick={handleGenerateNPCs}
                      disabled={generating || !apiKey.trim()}
                    >
                      {generating ? '生成中...' : '生成'}
                    </button>
                  </div>
                  <div className="section-config">
                    <div className="config-item">
                      <label>數量：</label>
                      <input
                        type="number"
                        min="1"
                        max="10"
                        value={generateConfig.npcs}
                        onChange={(e) => setGenerateConfig({...generateConfig, npcs: parseInt(e.target.value)})}
                        style={{width: '80px'}}
                      />
                    </div>
                  </div>
                  <p className="hint">建議：2-5 個（商人、任務給予者、守衛等）</p>
                </div>

                {/* 物品生成 */}
                <div className="generate-section">
                  <div className="section-header">
                    <h3>⚔️ 生成物品</h3>
                    <button
                      className="btn-primary btn-sm"
                      onClick={handleGenerateItems}
                      disabled={generating || !apiKey.trim()}
                    >
                      {generating ? '生成中...' : '生成'}
                    </button>
                  </div>
                  <div className="section-config">
                    <div className="config-item">
                      <label>數量：</label>
                      <input
                        type="number"
                        min="1"
                        max="30"
                        value={generateConfig.items}
                        onChange={(e) => setGenerateConfig({...generateConfig, items: parseInt(e.target.value)})}
                        style={{width: '80px'}}
                      />
                    </div>
                  </div>
                  <p className="hint">建議：10-20 個（武器、防具、消耗品、材料）</p>
                </div>

                {/* 任務生成 */}
                <div className="generate-section">
                  <div className="section-header">
                    <h3>📜 生成任務</h3>
                    <button
                      className="btn-primary btn-sm"
                      onClick={handleGenerateQuests}
                      disabled={generating || !apiKey.trim()}
                    >
                      {generating ? '生成中...' : '生成'}
                    </button>
                  </div>
                  <div className="section-config">
                    <div className="config-item">
                      <label>數量：</label>
                      <input
                        type="number"
                        min="1"
                        max="10"
                        value={generateConfig.quests}
                        onChange={(e) => setGenerateConfig({...generateConfig, quests: parseInt(e.target.value)})}
                        style={{width: '80px'}}
                      />
                    </div>
                  </div>
                  <p className="hint">建議：2-5 個（主線、支線、日常、挑戰）</p>
                </div>
              </div>

              <div className="info-box">
                💡 提示：可以分開生成各類內容，避免回應過長導致解析失敗。每次生成約需 20-40 秒。
              </div>
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={() => setShowGenerateModal(false)}>
                關閉
              </button>
            </div>
          </div>
        </div>
      )}

      {/* AI 回應重新解析彈窗 */}
      {showReparseModal && (
        <div className="modal-overlay">
          <div className="modal-container">
            <div className="modal-header">
              <h2>🔄 重新解析 AI 回應</h2>
              <button className="close-button" onClick={() => setShowReparseModal(false)}>×</button>
            </div>

            <div className="modal-body">
              <p>選擇要重新解析的 AI 回應文件：</p>
              
              {aiResponses.length === 0 ? (
                <div className="empty-state">
                  <p>此副本暫無已保存的 AI 回應</p>
                  <p className="hint">請先執行「AI 生成內容」</p>
                </div>
              ) : (
                <div className="ai-response-list">
                  {aiResponses.map((file, index) => (
                    <div key={index} className="ai-response-item">
                      <div className="file-info">
                        <div className="file-name">📄 {file.file_name}</div>
                        <div className="file-meta">
                          大小: {(file.size_bytes / 1024).toFixed(1)} KB
                        </div>
                      </div>
                      <button
                        className="btn-primary btn-sm"
                        onClick={() => handleReparse(file.file_path)}
                        disabled={reparsing}
                      >
                        {reparsing ? '解析中...' : '重新解析'}
                      </button>
                    </div>
                  ))}
                </div>
              )}

              <div className="info-box">
                💡 重新解析會使用已保存的 AI 回應，不會產生新的 API 費用
              </div>
            </div>

            <div className="modal-footer">
              <button className="btn-secondary" onClick={() => setShowReparseModal(false)}>
                關閉
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default DungeonEditor
