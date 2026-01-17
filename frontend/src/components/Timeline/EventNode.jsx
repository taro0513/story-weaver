import React from 'react'
import { Handle, Position } from 'react-flow-renderer'
import './EventNode.css'

function EventNode({ data }) {
  const { event, storyline, onEdit, onDelete, onSelect, selected } = data

  return (
    <div 
      className={`event-node ${selected ? 'selected' : ''}`}
      style={{ borderColor: storyline?.color || '#58a6ff' }}
      onClick={(e) => {
        if (e.shiftKey && onSelect) {
          e.stopPropagation()
          onSelect()
        }
      }}
    >
      <Handle type="target" position={Position.Left} />
      
      <div className="event-node-header">
        <span className="event-id mono">{event.event_id}</span>
        <div className="event-actions">
          {onSelect && (
            <button 
              onClick={(e) => {
                e.stopPropagation()
                onSelect()
              }} 
              title="選擇（或 Shift+點擊）"
              className={selected ? 'selected' : ''}
            >
              {selected ? '☑️' : '☐'}
            </button>
          )}
          <button onClick={onEdit} title="編輯">✏️</button>
          <button onClick={onDelete} title="刪除">🗑️</button>
        </div>
      </div>

      <div className="event-node-body">
        <h4 className="event-title">{event.title}</h4>
        <div 
          className="event-type"
          style={{
            background: `${storyline?.color || '#58a6ff'}20`,
            color: storyline?.color || '#58a6ff'
          }}
        >
          {event.event_type}
        </div>
        <p className="event-description">{event.description}</p>
        
        {event.characters_involved && event.characters_involved.length > 0 && (
          <div className="event-meta">
            <span>👥</span>
            <span>{event.characters_involved.join(', ')}</span>
          </div>
        )}

        {event.tags && event.tags.length > 0 && (
          <div className="event-tags">
            {event.tags.map((tag, i) => (
              <span key={i} className="tag">{tag}</span>
            ))}
          </div>
        )}
      </div>

      <Handle type="source" position={Position.Right} />
    </div>
  )
}

export default EventNode
