import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'
import * as api from '../services/api'
import './NPCEdit.css'

function NPCEdit() {
  const { npcId } = useParams()
  const navigate = useNavigate()
  const [npc, setNpc] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadData()
  }, [npcId])

  const loadData = async () => {
    try {
      setLoading(true)
      const response = await api.getNPC(npcId)
      setNpc(response.data)
    } catch (error) {
      console.error(error)
      toast.error('載入NPC數據失敗')
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (field, value) => {
    setNpc({ ...npc, [field]: value })
  }

  const handleDialogueChange = (index, field, value) => {
    const newDialogue = [...(npc.dialogue || [])]
    newDialogue[index] = { ...newDialogue[index], [field]: value }
    setNpc({ ...npc, dialogue: newDialogue })
  }

  const addDialogue = () => {
    const newDialogue = [...(npc.dialogue || []), { trigger: '', text: '' }]
    setNpc({ ...npc, dialogue: newDialogue })
  }

  const removeDialogue = (index) => {
    const newDialogue = npc.dialogue.filter((_, i) => i !== index)
    setNpc({ ...npc, dialogue: newDialogue })
  }

  const handleTradeChange = (index, field, value) => {
    const newTrades = [...(npc.trades || [])]
    newTrades[index] = { ...newTrades[index], [field]: value }
    setNpc({ ...npc, trades: newTrades })
  }

  const addTrade = () => {
    const newTrades = [...(npc.trades || []), { 
      give: '',
      receive: '',
      quantity_give: 1,
      quantity_receive: 1
    }]
    setNpc({ ...npc, trades: newTrades })
  }

  const removeTrade = (index) => {
    const newTrades = npc.trades.filter((_, i) => i !== index)
    setNpc({ ...npc, trades: newTrades })
  }

  const handleQuestChange = (index, field, value) => {
    const newQuests = [...(npc.quests || [])]
    newQuests[index] = { ...newQuests[index], [field]: value }
    setNpc({ ...npc, quests: newQuests })
  }

  const addQuest = () => {
    const newQuests = [...(npc.quests || []), { title: '', description: '', reward: '' }]
    setNpc({ ...npc, quests: newQuests })
  }

  const removeQuest = (index) => {
    const newQuests = npc.quests.filter((_, i) => i !== index)
    setNpc({ ...npc, quests: newQuests })
  }

  const handleSave = async () => {
    if (!npc.name?.trim()) {
      toast.error('請輸入NPC名稱')
      return
    }

    try {
      setSaving(true)
      await api.updateNPC(npcId, npc)
      toast.success('NPC數據已保存！')
    } catch (error) {
      console.error(error)
      toast.error('保存失敗：' + error.message)
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return <div className="loading">載入中...</div>
  }

  if (!npc) {
    return <div className="error">NPC不存在</div>
  }

  return (
    <div className="npc-edit">
      <div className="edit-header">
        <button className="back-btn" onClick={() => navigate(-1)}>
          ← 返回
        </button>
        <h1>編輯 NPC</h1>
        <button 
          className="save-btn" 
          onClick={handleSave}
          disabled={saving}
        >
          {saving ? '保存中...' : '保存'}
        </button>
      </div>

      <div className="edit-content">
        <div className="edit-section">
          <h2>基本信息</h2>
          <div className="form-grid">
            <div className="form-field">
              <label>名稱 *</label>
              <input
                type="text"
                value={npc.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                placeholder="輸入NPC名稱"
              />
            </div>

            <div className="form-field">
              <label>角色</label>
              <input
                type="text"
                value={npc.role || ''}
                onChange={(e) => handleChange('role', e.target.value)}
                placeholder="例：商人、守衛、導師"
              />
            </div>

            <div className="form-field full-width">
              <label>位置</label>
              <input
                type="text"
                value={npc.location || ''}
                onChange={(e) => handleChange('location', e.target.value)}
                placeholder="例：村莊入口、鐵匠鋪"
              />
            </div>
          </div>
        </div>

        <div className="edit-section">
          <h2>背景故事</h2>
          <textarea
            value={npc.story || ''}
            onChange={(e) => handleChange('story', e.target.value)}
            placeholder="輸入NPC的背景故事..."
            rows="5"
          />
        </div>

        <div className="edit-section">
          <h2>描述</h2>
          <textarea
            value={npc.description || ''}
            onChange={(e) => handleChange('description', e.target.value)}
            placeholder="輸入NPC的外觀、特徵描述..."
            rows="3"
          />
        </div>

        <div className="edit-section">
          <h2>對話
            <button className="add-btn" onClick={addDialogue}>
              + 新增對話
            </button>
          </h2>
          
          {npc.dialogue && npc.dialogue.length > 0 ? (
            <div className="items-list">
              {npc.dialogue.map((dialogue, index) => (
                <div key={index} className="item-card">
                  <div className="item-header">
                    <h4>對話 {index + 1}</h4>
                    <button 
                      className="remove-btn"
                      onClick={() => removeDialogue(index)}
                    >
                      刪除
                    </button>
                  </div>
                  <div className="item-fields">
                    <div className="form-field">
                      <label>觸發條件</label>
                      <input
                        type="text"
                        value={dialogue.trigger || ''}
                        onChange={(e) => handleDialogueChange(index, 'trigger', e.target.value)}
                        placeholder="例：初次見面、完成任務後"
                      />
                    </div>
                    <div className="form-field full-width">
                      <label>對話內容</label>
                      <textarea
                        value={dialogue.text || ''}
                        onChange={(e) => handleDialogueChange(index, 'text', e.target.value)}
                        placeholder="NPC說的話..."
                        rows="2"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加對話</p>
          )}
        </div>

        <div className="edit-section">
          <h2>交易
            <button className="add-btn" onClick={addTrade}>
              + 新增交易
            </button>
          </h2>
          
          {npc.trades && npc.trades.length > 0 ? (
            <div className="items-list">
              {npc.trades.map((trade, index) => (
                <div key={index} className="item-card">
                  <div className="item-header">
                    <h4>交易 {index + 1}</h4>
                    <button 
                      className="remove-btn"
                      onClick={() => removeTrade(index)}
                    >
                      刪除
                    </button>
                  </div>
                  <div className="trade-fields">
                    <div className="trade-section">
                      <label>玩家提供</label>
                      <input
                        type="text"
                        value={trade.give || ''}
                        onChange={(e) => handleTradeChange(index, 'give', e.target.value)}
                        placeholder="物品名稱"
                      />
                      <input
                        type="number"
                        value={trade.quantity_give || 1}
                        onChange={(e) => handleTradeChange(index, 'quantity_give', parseInt(e.target.value) || 1)}
                        placeholder="數量"
                        min="1"
                      />
                    </div>
                    <div className="trade-arrow">⇄</div>
                    <div className="trade-section">
                      <label>NPC提供</label>
                      <input
                        type="text"
                        value={trade.receive || ''}
                        onChange={(e) => handleTradeChange(index, 'receive', e.target.value)}
                        placeholder="物品名稱"
                      />
                      <input
                        type="number"
                        value={trade.quantity_receive || 1}
                        onChange={(e) => handleTradeChange(index, 'quantity_receive', parseInt(e.target.value) || 1)}
                        placeholder="數量"
                        min="1"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加交易</p>
          )}
        </div>

        <div className="edit-section">
          <h2>任務
            <button className="add-btn" onClick={addQuest}>
              + 新增任務
            </button>
          </h2>
          
          {npc.quests && npc.quests.length > 0 ? (
            <div className="items-list">
              {npc.quests.map((quest, index) => (
                <div key={index} className="item-card">
                  <div className="item-header">
                    <h4>任務 {index + 1}</h4>
                    <button 
                      className="remove-btn"
                      onClick={() => removeQuest(index)}
                    >
                      刪除
                    </button>
                  </div>
                  <div className="item-fields">
                    <div className="form-field">
                      <label>任務標題</label>
                      <input
                        type="text"
                        value={quest.title || ''}
                        onChange={(e) => handleQuestChange(index, 'title', e.target.value)}
                        placeholder="任務名稱"
                      />
                    </div>
                    <div className="form-field">
                      <label>任務獎勵</label>
                      <input
                        type="text"
                        value={quest.reward || ''}
                        onChange={(e) => handleQuestChange(index, 'reward', e.target.value)}
                        placeholder="例：金幣x100、經驗x500"
                      />
                    </div>
                    <div className="form-field full-width">
                      <label>任務描述</label>
                      <textarea
                        value={quest.description || ''}
                        onChange={(e) => handleQuestChange(index, 'description', e.target.value)}
                        placeholder="任務目標和要求..."
                        rows="2"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加任務</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default NPCEdit
