import React, { useState } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { ToastContainer } from 'react-toastify'
import Navbar from './components/Layout/Navbar'
import Sidebar from './components/Layout/Sidebar'
import StoryGenerator from './pages/StoryGenerator'
import TimelineMap from './pages/TimelineMap'
import StoryView from './pages/StoryView'
import DungeonEditor from './pages/DungeonEditor'
import MonsterEdit from './pages/MonsterEdit'
import NPCEdit from './pages/NPCEdit'
import ItemEdit from './pages/ItemEdit'
import './App.css'

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <div className="app">
      <Navbar onToggleSidebar={() => setSidebarOpen(!sidebarOpen)} />
      
      <div className="app-content">
        <Sidebar isOpen={sidebarOpen} />
        
        <main className={`main-content ${sidebarOpen ? 'sidebar-open' : ''}`}>
          <Routes>
            <Route path="/" element={<Navigate to="/generator" replace />} />
            <Route path="/generator" element={<StoryGenerator />} />
            <Route path="/timeline" element={<TimelineMap />} />
            <Route path="/story" element={<StoryView />} />
            <Route path="/dungeon" element={<DungeonEditor />} />
            <Route path="/monster/:monsterId" element={<MonsterEdit />} />
            <Route path="/npc/:npcId" element={<NPCEdit />} />
            <Route path="/item/:itemId" element={<ItemEdit />} />
          </Routes>
        </main>
      </div>

      <ToastContainer
        position="top-right"
        autoClose={3000}
        hideProgressBar={false}
        newestOnTop
        closeOnClick
        rtl={false}
        pauseOnFocusLoss
        draggable
        pauseOnHover
        theme="dark"
      />
    </div>
  )
}

export default App
