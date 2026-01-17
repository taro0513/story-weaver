import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { toast } from 'react-toastify'
import * as api from '../services/api'
import './MonsterEdit.css'

function MonsterEdit() {
  const { monsterId } = useParams()
  const navigate = useNavigate()
  const [monster, setMonster] = useState(null)
  const [elements, setElements] = useState([])
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadData()
  }, [monsterId])

  const loadData = async () => {
    try {
      setLoading(true)
      const [monsterRes, elementsRes] = await Promise.all([
        api.getMonster(monsterId),
        api.getElements()
      ])
      setMonster(monsterRes.data)
      setElements(elementsRes.data || [])
    } catch (error) {
      console.error(error)
      toast.error('載入怪物數據失敗')
    } finally {
      setLoading(false)
    }
  }

  const handleChange = (field, value) => {
    setMonster({ ...monster, [field]: value })
  }

  const handleAbilityChange = (index, field, value) => {
    const newAbilities = [...(monster.abilities || [])]
    newAbilities[index] = { ...newAbilities[index], [field]: value }
    setMonster({ ...monster, abilities: newAbilities })
  }

  const addAbility = () => {
    const newAbilities = [...(monster.abilities || []), { name: '', description: '', cooldown: 0 }]
    setMonster({ ...monster, abilities: newAbilities })
  }

  const removeAbility = (index) => {
    const newAbilities = monster.abilities.filter((_, i) => i !== index)
    setMonster({ ...monster, abilities: newAbilities })
  }

  const handleSave = async () => {
    if (!monster.name?.trim()) {
      toast.error('請輸入怪物名稱')
      return
    }

    try {
      setSaving(true)
      await api.updateMonster(monsterId, monster)
      toast.success('怪物數據已保存！')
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

  if (!monster) {
    return <div className="error">怪物不存在</div>
  }

  return (
    <div className="monster-edit">
      <div className="edit-header">
        <button className="back-btn" onClick={() => navigate(-1)}>
          ← 返回
        </button>
        <h1>編輯怪物</h1>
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
                value={monster.name || ''}
                onChange={(e) => handleChange('name', e.target.value)}
                placeholder="輸入怪物名稱"
              />
            </div>

            <div className="form-field">
              <label>類型 *</label>
              <select
                value={monster.type || '小怪'}
                onChange={(e) => handleChange('type', e.target.value)}
              >
                <option value="小怪">小怪</option>
                <option value="菁英怪">菁英怪</option>
                <option value="Boss">Boss</option>
              </select>
            </div>

            <div className="form-field">
              <label>元素</label>
              <select
                value={monster.element_id || ''}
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

            <div className="form-field">
              <label>生成位置</label>
              <input
                type="text"
                value={monster.spawn_location || ''}
                onChange={(e) => handleChange('spawn_location', e.target.value)}
                placeholder="例：洞穴深處、森林邊緣"
              />
            </div>
          </div>
        </div>

        <div className="edit-section">
          <h2>屬性數值</h2>
          <div className="stats-grid">
            <div className="stat-field">
              <label>生命值</label>
              <input
                type="number"
                value={monster.health || 0}
                onChange={(e) => handleChange('health', parseInt(e.target.value) || 0)}
                min="1"
              />
            </div>

            <div className="stat-field">
              <label>攻擊力</label>
              <input
                type="number"
                value={monster.attack || 0}
                onChange={(e) => handleChange('attack', parseInt(e.target.value) || 0)}
                min="0"
              />
            </div>

            <div className="stat-field">
              <label>防禦力</label>
              <input
                type="number"
                value={monster.defense || 0}
                onChange={(e) => handleChange('defense', parseInt(e.target.value) || 0)}
                min="0"
              />
            </div>
          </div>
        </div>

        <div className="edit-section">
          <h2>背景故事</h2>
          <textarea
            value={monster.story || ''}
            onChange={(e) => handleChange('story', e.target.value)}
            placeholder="輸入怪物的背景故事..."
            rows="5"
          />
        </div>

        <div className="edit-section">
          <h2>描述</h2>
          <textarea
            value={monster.description || ''}
            onChange={(e) => handleChange('description', e.target.value)}
            placeholder="輸入怪物的外觀、特徵描述..."
            rows="3"
          />
        </div>

        <div className="edit-section">
          <h2>生成條件</h2>
          <textarea
            value={monster.spawn_conditions || ''}
            onChange={(e) => handleChange('spawn_conditions', e.target.value)}
            placeholder="輸入怪物的生成條件，例：夜晚、雨天、特定事件觸發等"
            rows="2"
          />
        </div>

        <div className="edit-section">
          <h2>技能
            <button className="add-ability-btn" onClick={addAbility}>
              + 新增技能
            </button>
          </h2>
          
          {monster.abilities && monster.abilities.length > 0 ? (
            <div className="abilities-list">
              {monster.abilities.map((ability, index) => (
                <div key={index} className="ability-item">
                  <div className="ability-header">
                    <h4>技能 {index + 1}</h4>
                    <button 
                      className="remove-btn"
                      onClick={() => removeAbility(index)}
                    >
                      刪除
                    </button>
                  </div>
                  <div className="ability-fields">
                    <div className="form-field">
                      <label>技能名稱</label>
                      <input
                        type="text"
                        value={ability.name || ''}
                        onChange={(e) => handleAbilityChange(index, 'name', e.target.value)}
                        placeholder="例：火焰爆發"
                      />
                    </div>
                    <div className="form-field">
                      <label>冷卻時間（秒）</label>
                      <input
                        type="number"
                        value={ability.cooldown || 0}
                        onChange={(e) => handleAbilityChange(index, 'cooldown', parseInt(e.target.value) || 0)}
                        min="0"
                      />
                    </div>
                    <div className="form-field full-width">
                      <label>技能描述</label>
                      <textarea
                        value={ability.description || ''}
                        onChange={(e) => handleAbilityChange(index, 'description', e.target.value)}
                        placeholder="技能效果、傷害範圍等"
                        rows="2"
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="empty-state">尚未添加技能</p>
          )}
        </div>
      </div>
    </div>
  )
}

export default MonsterEdit
