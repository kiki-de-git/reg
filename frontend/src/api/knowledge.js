import { http } from './http'

export const listKnowledgeBases = () => http.get('/knowledge-bases')
export const createKnowledgeBase = (payload) => http.post('/knowledge-bases', payload)
export const deleteKnowledgeBase = (id) => http.delete(`/knowledge-bases/${id}`)
export const uploadDocument = (knowledgeBaseId, file) => {
  const data = new FormData()
  data.append('file', file)
  return http.post(`/knowledge-bases/${knowledgeBaseId}/documents`, data)
}
export const listDocuments = (knowledgeBaseId) => http.get(`/knowledge-bases/${knowledgeBaseId}/documents`)
export const listDocumentChunks = (documentId) => http.get(`/knowledge-bases/documents/${documentId}/chunks`)
