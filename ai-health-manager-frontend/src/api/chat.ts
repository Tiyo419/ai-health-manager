import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export interface Message {
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp?: string
}

export interface Session {
  id: string
  title: string
  lastMessage: string
  time: string
  messageCount?: number
}

export interface ChatHistoryResponse {
  session_id: string
  messages: Message[]
  total: number
}

// 发送消息（非流式）
export async function sendMessage(message: string, sessionId?: string) {
  const formData = new FormData()
  formData.append('message', message)
  if (sessionId) {
    formData.append('session_id', sessionId)
  }

  const response = await fetch(`${API_BASE_URL}/api/chat/send`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.detail || '发送消息失败')
  }

  return response.json()
}

// 获取会话列表
export async function getSessions(): Promise<Session[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/sessions`, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    })

    if (!response.ok) {
      console.warn('获取会话列表失败，使用本地数据')
      return getMockSessions()
    }

    const data = await response.json()
    return data.sessions || []
  } catch (error) {
    console.warn('API调用失败，使用本地数据:', error)
    return getMockSessions()
  }
}

// 获取聊天历史
export async function getChatHistory(sessionId: string): Promise<Message[]> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/chat/history?session_id=${sessionId}&limit=50`,
      {
        method: 'GET',
        headers: {
          'Accept': 'application/json',
        },
      }
    )

    if (!response.ok) {
      console.warn('获取聊天历史失败')
      return []
    }

    const data = await response.json()
    return data.messages || []
  } catch (error) {
    console.warn('获取聊天历史失败:', error)
    return []
  }
}

// 创建新会话
export async function createSession(): Promise<Session> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/session`, {
      method: 'POST',
      headers: {
        'Accept': 'application/json',
      },
    })

    if (!response.ok) {
      throw new Error('创建会话失败')
    }

    const data = await response.json()
    return {
      id: data.session_id,
      title: data.title || '新对话',
      lastMessage: '',
      time: '刚刚',
    }
  } catch (error) {
    console.warn('创建会话失败，使用本地会话:', error)
    return {
      id: Date.now().toString(),
      title: `新对话 ${Date.now()}`,
      lastMessage: '',
      time: '刚刚',
    }
  }
}

// 获取推荐问题
export async function getSuggestions(): Promise<string[]> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat/suggestions`, {
      method: 'GET',
      headers: {
        'Accept': 'application/json',
      },
    })

    if (!response.ok) {
      return getMockSuggestions()
    }

    const data = await response.json()
    return data.suggestions || []
  } catch (error) {
    return getMockSuggestions()
  }
}

// Mock数据 - 会话列表
function getMockSessions(): Session[] {
  return [
    {
      id: '1',
      title: '健康咨询',
      lastMessage: '请问如何改善睡眠质量？',
      time: '刚刚',
      messageCount: 5,
    },
    {
      id: '2',
      title: '饮食分析',
      lastMessage: '今天的早餐营养搭配如何？',
      time: '2小时前',
      messageCount: 12,
    },
    {
      id: '3',
      title: '运动建议',
      lastMessage: '适合我的运动计划是什么？',
      time: '昨天',
      messageCount: 8,
    },
  ]
}

// Mock数据 - 推荐问题
function getMockSuggestions(): string[] {
  return [
    '🍎 分析我的饮食',
    '🏃 今日运动建议',
    '😴 改善睡眠质量',
    '🌤️ 空气质量查询',
    '💊 维生素补充建议',
    '🥤 每日饮水量计算',
  ]
}

export default {
  sendMessage,
  getSessions,
  getChatHistory,
  createSession,
  getSuggestions,
}
