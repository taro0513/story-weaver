import React, { useState } from 'react'
import './EventModal.css'

function EventModal({ event, storylines, onClose, onSave }) {
  const [formData, setFormData] = useState(event || {
    storyline_id: storylines[0]?.id || 'main',
    title: '',
    event_type: '重大事件',
    description: '',
    timestamp: '',
    characters_involved: [],
    tags: [],
  })

  const handleArrayInput = (value) => {
    return value.split(',').map(s => s.trim()).filter(s => s.length > 0)
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    onSave(formData)
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2 className="modal-title">
            {event ? '編輯事件' : '新增事件'}
          </h2>
          <button className="close-btn" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit} className="modal-body">
          <div className="form-group">
            <label className="form-label">故事線</label>
            <select
              className="form-select"
              value={formData.storyline_id}
              onChange={(e) => setFormData({ ...formData, storyline_id: e.target.value })}
            >
              {storylines.map(s => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">標題</label>
            <input
              type="text"
              className="form-input"
              value={formData.title}
              onChange={(e) => setFormData({ ...formData, title: e.target.value })}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">時間戳記</label>
            <input
              type="text"
              className="form-input"
              value={formData.timestamp || ''}
              onChange={(e) => setFormData({ ...formData, timestamp: e.target.value })}
              placeholder="例如：第三紀元 第10天"
            />
          </div>

          <div className="form-group">
            <label className="form-label">類型</label>
            <select
              className="form-select"
              value={formData.event_type}
              onChange={(e) => setFormData({ ...formData, event_type: e.target.value })}
            >
              <option value="世界創建">世界創建</option>
              <option value="角色登場">角色登場</option>
              <option value="重大事件">重大事件</option>
              <option value="劇情轉折">劇情轉折</option>
              <option value="任務開始">任務開始</option>
              <option value="任務結束">任務結束</option>
              <option value="衝突">衝突</option>
              <option value="解決">解決</option>
              <option value="發現">發現</option>
              <option value="關係變化">關係變化</option>
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">描述</label>
            <textarea
              className="form-textarea"
              value={formData.description}
              onChange={(e) => setFormData({ ...formData, description: e.target.value })}
              rows={4}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">涉及角色 (逗號分隔)</label>
            <input
              type="text"
              className="form-input"
              value={Array.isArray(formData.characters_involved) ? formData.characters_involved.join(', ') : ''}
              onChange={(e) => setFormData({ 
                ...formData, 
                characters_involved: handleArrayInput(e.target.value) 
              })}
              placeholder="例如：梅林·星辰, 亞瑟·聖光"
            />
          </div>

          <div className="form-group">
            <label className="form-label">標籤 (逗號分隔)</label>
            <input
              type="text"
              className="form-input"
              value={Array.isArray(formData.tags) ? formData.tags.join(', ') : ''}
              onChange={(e) => setFormData({ 
                ...formData, 
                tags: handleArrayInput(e.target.value) 
              })}
              placeholder="例如：魔物影響, 村莊危機"
            />
          </div>

          <div className="modal-actions">
            <button type="button" className="btn-secondary" onClick={onClose}>
              取消
            </button>
            <button type="submit" className="btn-primary">
              保存
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default EventModal
