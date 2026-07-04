import { http } from './http'

export const listConversations = () => http.get('/chat/conversations')
export const createConversation = (payload) => http.post('/chat/conversations', payload)
export const getConversation = (id) => http.get(`/chat/conversations/${id}`)
export const deleteConversation = (id) => http.delete(`/chat/conversations/${id}`)
export const askQuestion = (payload) => http.post('/chat/ask', payload)
