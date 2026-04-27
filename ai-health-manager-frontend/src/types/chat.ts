export interface ChatMessage {
  id: string
  type: 'user' | 'ai' | 'system'
  content: string
  timestamp: number
  citations?: Citation[]
  attachments?: Attachment[]
  isStreaming?: boolean
}

export interface Citation {
  source: string
  content: string
}

export interface Attachment {
  type: 'image'
  url: string
}

export interface ChatSession {
  id: string
  title: string
  lastMessage: string
  timestamp: number
  messageCount: number
}

export interface SendMessageRequest {
  message: string
  sessionId?: string
  attachments?: File[]
}

export interface SendMessageResponse {
  reply: string
  citations: Citation[]
  suggestedQuestions: string[]
  safetyFlag?: string
  intent?: string
}

export interface StreamMessageChunk {
  content?: string
  citations?: Citation[]
  suggestedQuestions?: string[]
  done?: boolean
}
