import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'
import * as api from '../services/api'
import './ItemEdit.css'

function ItemEdit() {
  const { itemId } = useParams()
  const navigate = useNavigate()
  const [item, setItem] = useState(null)
  const [elements, setElements] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadData()
  }, [itemId])

  const loadData = async () => {
    try {
      setLoading(true)
      const [itemRes, elementsRes] = await Promise.all([
        api.getItem(itemId),
        api.getElements()
      ])
      setItem(itemRes.data)
      setElements(elementsRes.data || [])
    } catch (error) {
      console.error(error)
      toast.error('載入物品數據失敗')
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (field, value) => {
    setItem({ ...item, [field]: value })
  }

  const handleStatChange = (key, value) => {
    const newStats = { ...(item.stats || {}), [key]: value }
    setItem({ ...item, stats: newStats })
  }

  const removeStat = (key) => {
    const newStats = { ...item.stats }
    delete newStats[key]
    setItem({ ...item, stats: newStats })
  }

  const addStat = () => {
    const key = prompt('請輸入屬性名稱（例：攻擊力、防禦力、生命值）')
    if (key && key.trim()) {
      handleStatChange(key.trim(), 0)
    }
  }

  const handleEffectChange = (index, field, value) => {
    const newEffects = [...(item.effects || [])]
    newEffects[index] = { ...newEffects[index], [field]: value }
    setItem({ ...item, effects: newEffects })
  }

  const addEffect = () => {
    const newEffects = [...(item.effects || []), { name: '', description: '', duration: 0 }]
    setItem({ ...item, effects: newEffects })
  }

  const removeEffect = (index) => {
    const newEffects = item.effects.filter((_, i) => i !== index)
    setItem({ ...item, effects: newEffects })
  }

  const handleSave = async () => {
    if (!item.name?.trim()) {
      toast.error('請輸入物品名稱')
      return
    }

    try {
      setSaving(true)
      await api.updateItem(itemId, item)
      toast.success('物品數據已保存！')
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

  if (!item) {
    return <div className="error">物品不存在</div>
  }

  return (
    <div className="item-edit">
      <div className="edit-header">
        <button className="back-btn" onClick={() => navigate(-1)}>
          ← 返回
        </button>
        <h1>編輯物品</h1>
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
                value={item.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                placeholder="輸入物品名稱"
              />
            </div>

            <div className="form-field">
              <label>類型 *</label>
              <select
                value={item.type || '材料'}
                onChange={(e) => handleChange('type', e.target.value)}
              >
                <option value="武器">武器</option>
                <option value="防具">防具</option>
                <option value="消耗品">消耗品</option>
                <option value="材料">材料</option>
                <option value="特殊">特殊</option>
              </select>
            </div>

            <div className="form-field">
              <label>稀有度</label>
              <select
                value={item.rarity || '普通'}
                onChange={(e) => handleChange('rarity', e.target.value)}
              >
                <option value="普通">普通</option>
                <option value="稀有">稀有</option>
                <option value="史詩">史詩</option>
                <option value="傳說">傳說</option>
              </select>
            </div>

            <div className="form-field">
              <label>元素</label>
              <select
                value={item.element_id || ''}
                onChange={(e) => handleChange('element_id', e.target.value || null)}
              >
                <option value="">無</option>
                {elements.map(elem => (
                  <option key={elem.id} value={elem.id}>
                    {elem.icon} {elem.name}
                  </option>
                ))}
              </select>
            </div>

            <div className="form-field full-width">
              <label>獲得方式</label>
              <input
                type="text"
                value={item.acquisition_method || ''}
                onChange={(e) => handleChange('acquisition_method', e.target.value)}
                placeholder="例：怪物掉落、任務獎勵、NPC交易"
              />
            </div>
          </div>
        </div>

        <div className="edit-section">
          <h2>背景故事</h2>
          <textarea
            value={item.story || ''}
            onChange={(e) => handleChange('story', e.target.value)}
            placeholder="輸入物品的背景故事..."
            rows="5"
          />
        </div>

        <div className="edit-section">
          <h2>物品說明</h2>
          <textarea
            value={item.description || ''}
            onChange={(e) => handleChange('description', e.target.value)}
            placeholder="輸入物品的功能、用途說明..."
            rows="3"
          />
        </div>

        <div className="edit-section">
          <h2>傳說</h2>
          <textarea
            value={item.lore || ''}
            onChange={(e) => handleChange('lore', e.target.value)}
            placeholder="輸入物品的傳說、歷史..."
            rows="3"
          />
        </div>

        <div className="edit-section">
          <h2>屬性加成
            <button className="add-btn" onClick={addStat}>
              + 新增屬性
            </button>
          </h2>
          
          {item.stats && Object.keys(item.stats).length > 0 ? (
            <div className="stats-list">
              {Object.entries(item.stats).map(([key, value]) => (
                <div key={key} className="stat-row">
                  <div className="stat-name">{key}</div>
                  <input
                    type="number"
                    value={value || 0}
                    onChange={(e) => handleStatChange(key, parseInt(e.target.value) || 0)}
                    className="stat-value"
                  />
                  <button 
                    className="remove-stat-btn"
                    onClick={() => removeStat(key)}
                    title="刪除"
                  >
                    ×
                  </button>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加屬性</p>
          )}
        </div>

        <div className="edit-section">
          <h2>特殊效果
            <button className="add-btn" onClick={addEffect}>
              + 新增效果
            </button>
          </h2>
          
          {item.effects && item.effects.length > 0 ? (
            <div className="effects-list">
              {item.effects.map((effect, index) => (
                <div key={index} className="effect-card">
                  <div className="effect-header">
                    <h4>效果 {index + 1}</h4>
                    <button 
                      className="remove-btn"
                      onClick={() => removeEffect(index)}
                    >
                      刪除
                    </button>
                  </div>
                  <div className="effect-fields">
                    <div className="form-field">
                      <label>效果名稱</label>
                      <input
                        type="text"
                        value={effect.name || ''}
                        onChange={(e) => handleEffectChange(index, 'name', e.target.value)}
                        placeholder="例：火焰傷害、生命恢復"
                      />
                    </div>
                    <div className="form-field">
                      <label>持續時間（秒）</label>
                      <input
                        type="number"
                        value={effect.duration || 0}
                        onChange={(e) => handleEffectChange(index, 'duration', parseInt(e.target.value) || 0)}
                        min="0"
                      />
                    </div>
                    <div className="form-field full-width">
                      <label>效果描述</label>
                      <textarea
                        value={effect.description || ''}
                        onChange={(e) => handleEffectChange(index, 'description', e.target.value)}
                        placeholder="效果的具體說明..."
                        rows="2"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加特殊效果</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default ItemEdit
