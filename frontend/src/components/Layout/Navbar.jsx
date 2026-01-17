import React from 'react'
import { Link, useLocation } from 'react-router-dom'
import { FaBars, FaGithub } from 'react-icons/fa'
import './Navbar.css'

function Navbar({ onToggleSidebar }) {
  const location = useLocation()

  return (
    <nav className="navbar">
      <div className="navbar-left">
        <button className="menu-btn" onClick={onToggleSidebar}>
          <FaBars />
        </button>
        <Link to="/" className="navbar-brand">
          <span className="brand-icon">✨</span>
          <span className="brand-text orbitron">Story Weaver</span>
        </Link>
      </div>

      <div className="navbar-center">
        <Link 
          to="/generator" 
          className={`nav-link ${location.pathname === '/generator' ? 'active' : ''}`}
        >
          <span>📝</span>
          <span>故事生成器</span>
        </Link>
        <Link 
          to="/timeline" 
          className={`nav-link ${location.pathname === '/timeline' ? 'active' : ''}`}
        >
          <span>🗺️</span>
          <span>時間線地圖</span>
        </Link>
        <Link 
          to="/story" 
          className={`nav-link ${location.pathname === '/story' ? 'active' : ''}`}
        >
          <span>📚</span>
          <span>故事查看</span>
        </Link>
        <Link 
          to="/dungeon" 
          className={`nav-link ${location.pathname === '/dungeon' ? 'active' : ''}`}
        >
          <span>⚔️</span>
          <span>副本編輯器</span>
        </Link>
      </div>

      <div className="navbar-right">
        <a 
          href="https://github.com" 
          target="_blank" 
          rel="noopener noreferrer"
          className="icon-btn"
        >
          <FaGithub />
        </a>
      </div>
    </nav>
  )
}

export default Navbar
