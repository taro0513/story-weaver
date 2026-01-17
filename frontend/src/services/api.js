import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 世界狀態
export const getWorldState = () => api.get('/world-state')
export const setWorldState = (data) => api.post('/world-state', data)

// 時間線
export const getTimeline = () => api.get('/timeline')
export const addEvent = (event) => api.post('/timeline', event)
export const updateEvent = (eventId, updates) => api.put(`/timeline/${eventId}`, updates)
export const deleteEvent = (eventId) => api.delete(`/delete-event/${eventId}`)

// 事實
export const getFacts = () => api.get('/facts')

// 統計
export const getStats = () => api.get('/stats')

// 提示詞生成
export const generatePrompt = (request, type = 'generate') => 
  api.post('/generate-prompt', { request, type })

// Claude API
export const callClaude = (apiKey, prompt) => 
  api.post('/claude', { api_key: apiKey, prompt })

// 時間線地圖
export const getTimelineMap = () => api.get('/timeline-map')
export const saveTimelineMap = (data) => api.post('/timeline-map', data)

// 匯出/匯入
export const exportData = () => api.get('/export')
export const importData = (data) => api.post('/import', data)

// 重新生成故事
export const regenerateStory = (apiKey, timelineData) =>
  api.post('/regenerate-story', { api_key: apiKey, timeline_data: timelineData })

// 故事線摘要
export const getStorylineSummary = (storylineId) => api.get(`/storyline/${storylineId}/summary`)
export const generateStorylineSummary = (storylineId, apiKey) => 
  api.post(`/storyline/${storylineId}/summary`, { api_key: apiKey })
export const updateStorylineSummary = (storylineId, summary) =>
  api.put(`/storyline/${storylineId}/summary`, { summary })

// Minecraft 副本系統
export const getDungeons = () => api.get('/dungeons')
export const getDungeon = (dungeonId) => api.get(`/dungeons/${dungeonId}`)
export const createDungeon = (data) => api.post('/dungeons', data)
export const updateDungeon = (dungeonId, data) => api.put(`/dungeons/${dungeonId}`, data)
export const deleteDungeon = (dungeonId) => api.delete(`/dungeons/${dungeonId}`)
export const generateDungeonContent = (dungeonId, apiKey) =>
  api.post(`/dungeons/${dungeonId}/generate`, { api_key: apiKey })
export const generateMonsters = (dungeonId, apiKey, count, includeBoss = true) =>
  api.post(`/dungeons/${dungeonId}/generate-monsters`, { api_key: apiKey, count, include_boss: includeBoss })
export const generateNPCs = (dungeonId, apiKey, count) =>
  api.post(`/dungeons/${dungeonId}/generate-npcs`, { api_key: apiKey, count })
export const generateItems = (dungeonId, apiKey, count) =>
  api.post(`/dungeons/${dungeonId}/generate-items`, { api_key: apiKey, count })
export const generateQuests = (dungeonId, apiKey, count) =>
  api.post(`/dungeons/${dungeonId}/generate-quests`, { api_key: apiKey, count })
export const getAIResponses = (dungeonId) => api.get(`/dungeons/${dungeonId}/ai-responses`)
export const reparseAIResponse = (dungeonId, filePath) =>
  api.post(`/dungeons/${dungeonId}/reparse?file_path=${encodeURIComponent(filePath)}`)

// 怪物
export const getMonster = (monsterId) => api.get(`/monsters/${monsterId}`)
export const getMonsters = (dungeonId) => api.get(`/dungeons/${dungeonId}/monsters`)
export const createMonster = (dungeonId, data) => api.post(`/dungeons/${dungeonId}/monsters`, data)
export const updateMonster = (monsterId, data) => api.put(`/monsters/${monsterId}`, data)
export const deleteMonster = (monsterId) => api.delete(`/monsters/${monsterId}`)

// NPC
export const getNPC = (npcId) => api.get(`/npcs/${npcId}`)
export const getNPCs = (dungeonId) => api.get(`/dungeons/${dungeonId}/npcs`)
export const createNPC = (dungeonId, data) => api.post(`/dungeons/${dungeonId}/npcs`, data)
export const updateNPC = (npcId, data) => api.put(`/npcs/${npcId}`, data)
export const deleteNPC = (npcId) => api.delete(`/npcs/${npcId}`)

// 物品
export const getItem = (itemId) => api.get(`/items/${itemId}`)
export const getItems = (dungeonId) => api.get(`/dungeons/${dungeonId}/items`)
export const createItem = (dungeonId, data) => api.post(`/dungeons/${dungeonId}/items`, data)
export const updateItem = (itemId, data) => api.put(`/items/${itemId}`, data)
export const deleteItem = (itemId) => api.delete(`/items/${itemId}`)

// 元素系統
export const getElements = () => api.get('/elements')
export const getElement = (elementId) => api.get(`/elements/${elementId}`)
export const createElement = (data) => api.post('/elements', data)
export const updateElement = (elementId, data) => api.put(`/elements/${elementId}`, data)
export const deleteElement = (elementId) => api.delete(`/elements/${elementId}`)

// 任務系統
export const getQuests = (dungeonId) => api.get(`/dungeons/${dungeonId}/quests`)
export const getQuest = (questId) => api.get(`/quests/${questId}`)
export const createQuest = (dungeonId, data) => api.post(`/dungeons/${dungeonId}/quests`, data)
export const updateQuest = (questId, data) => api.put(`/quests/${questId}`, data)
export const deleteQuest = (questId) => api.delete(`/quests/${questId}`)
export const activateQuest = (questId) => api.post(`/quests/${questId}/activate`)
export const deactivateQuest = (questId) => api.post(`/quests/${questId}/deactivate`)

export default api
