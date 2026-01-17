import { create } from 'zustand'
import * as api from '../services/api'

const useStore = create((set, get) => ({
  // 狀態
  worldState: null,
  timeline: [],
  facts: [],
  stats: null,
  storylines: [],
  connections: [],
  loading: false,
  error: null,

  // 世界狀態
  fetchWorldState: async () => {
    try {
      set({ loading: true, error: null })
      const response = await api.getWorldState()
      set({ worldState: response.data, loading: false })
    } catch (error) {
      set({ error: error.message, loading: false })
    }
  },

  updateWorldState: async (data) => {
    try {
      set({ loading: true, error: null })
      await api.setWorldState(data)
      set({ worldState: data, loading: false })
    } catch (error) {
      set({ error: error.message, loading: false })
    }
  },

  // 時間線
  fetchTimeline: async () => {
    try {
      set({ loading: true, error: null })
      const response = await api.getTimeline()
      set({ timeline: response.data, loading: false })
    } catch (error) {
      set({ error: error.message, loading: false })
    }
  },

  addTimelineEvent: async (event) => {
    try {
      set({ loading: true, error: null })
      const response = await api.addEvent(event)
      const timeline = [...get().timeline, response.data.event]
      set({ timeline, loading: false })
      return response.data.event
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  deleteTimelineEvent: async (eventId) => {
    try {
      set({ loading: true, error: null })
      await api.deleteEvent(eventId)
      const timeline = get().timeline.filter(e => e.event_id !== eventId)
      set({ timeline, loading: false })
    } catch (error) {
      set({ error: error.message, loading: false })
    }
  },

  // 事實
  fetchFacts: async () => {
    try {
      const response = await api.getFacts()
      set({ facts: response.data })
    } catch (error) {
      set({ error: error.message })
    }
  },

  // 統計
  fetchStats: async () => {
    try {
      const response = await api.getStats()
      set({ stats: response.data })
    } catch (error) {
      set({ error: error.message })
    }
  },

  // 獲取故事線列表
  fetchStorylines: async () => {
    try {
      const timelineMap = await api.getTimelineMap()
      set({ storylines: timelineMap.data.storylines || [] })
    } catch (error) {
      set({ error: error.message })
    }
  },

  // 時間線地圖
  fetchTimelineMap: async () => {
    try {
      set({ loading: true, error: null })
      const response = await api.getTimelineMap()
      set({ 
        storylines: response.data.storylines,
        timeline: response.data.events,
        connections: response.data.connections,
        loading: false 
      })
    } catch (error) {
      set({ error: error.message, loading: false })
    }
  },

  saveTimelineMap: async () => {
    try {
      set({ loading: true, error: null })
      const { storylines, timeline, connections } = get()
      await api.saveTimelineMap({ 
        storylines, 
        events: timeline, 
        connections 
      })
      set({ loading: false })
    } catch (error) {
      set({ error: error.message, loading: false })
      throw error
    }
  },

  updateEvent: async (eventId, updates) => {
    try {
      await api.updateEvent(eventId, updates)
      const timeline = get().timeline.map(e =>
        e.event_id === eventId ? { ...e, ...updates } : e
      )
      set({ timeline })
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  deleteEvent: async (eventId) => {
    try {
      await api.deleteEvent(eventId)
      const timeline = get().timeline.filter(e => e.event_id !== eventId)
      const connections = get().connections.filter(
        c => c.from !== eventId && c.to !== eventId
      )
      set({ timeline, connections })
    } catch (error) {
      set({ error: error.message })
      throw error
    }
  },

  addStoryline: (storyline) => {
    const storylines = [...get().storylines, storyline]
    set({ storylines })
  },

  addConnection: (connection) => {
    const connections = [...get().connections, connection]
    set({ connections })
  },

  // 清除錯誤
  clearError: () => set({ error: null }),
}))

export default useStore
