import React, { useEffect } from 'react'
import useStore from '../../store/useStore'
import { FaChartBar, FaBook, FaClock } from 'react-icons/fa'
import './Sidebar.css'

function Sidebar({ isOpen }) {
  const { stats, fetchStats } = useStore()

  useEffect(() => {
    fetchStats()
  }, [])

  return (
    <aside className={`sidebar ${isOpen ? 'open' : ''}`}>
      <div className="sidebar-section">
        <h3 className="section-title">
          <FaChartBar />
          <span>統計資訊</span>
        </h3>
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-value orbitron">{stats?.total_events || 0}</div>
            <div className="stat-label">事件總數</div>
          </div>
          <div className="stat-card">
            <div className="stat-value orbitron">{stats?.total_facts || 0}</div>
            <div className="stat-label">已確立事實</div>
          </div>
        </div>
      </div>

      <div className="sidebar-section">
        <h3 className="section-title">
          <FaBook />
          <span>事件類型分布</span>
        </h3>
        <div className="event-types">
          {stats?.event_types && Object.entries(stats.event_types).map(([type, count]) => (
            <div key={type} className="event-type-item">
              <span className="event-type-name">{type}</span>
              <span className="event-type-count mono">{count}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="sidebar-section">
        <h3 className="section-title">
          <FaClock />
          <span>快速操作</span>
        </h3>
        <div className="quick-actions">
          <button className="quick-action-btn">
            <span>📥</span>
            <span>匯入數據</span>
          </button>
          <button className="quick-action-btn">
            <span>📤</span>
            <span>匯出數據</span>
          </button>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
