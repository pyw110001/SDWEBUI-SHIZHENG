/**
 * API 客户端
 */
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 项目 API
export const projectApi = {
  list: () => api.get('/projects'),
  get: (id: number) => api.get(`/projects/${id}`),
  create: (data: { name: string; description?: string }) =>
    api.post('/projects', data),
  update: (id: number, data: { name?: string; description?: string }) =>
    api.put(`/projects/${id}`, data),
  delete: (id: number) => api.delete(`/projects/${id}`),
}

// 生成 API
export const generateApi = {
  img2img: async (formData: FormData) => {
    return api.post('/generate/img2img', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// 编辑 API
export const editApi = {
  inpaint: async (formData: FormData) => {
    return api.post('/edit/inpaint', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// 资产 API
export const assetApi = {
  get: (id: number) => api.get(`/assets/${id}`),
  getImage: (id: number) => `${API_URL}/api/assets/${id}/image`,
  getMetadata: (id: number) => api.get(`/assets/${id}/metadata`),
  getVersions: (id: number) => api.get(`/assets/${id}/versions`),
  delete: (id: number) => api.delete(`/assets/${id}`),
}

// 预设 API
export const presetApi = {
  list: (category?: string) =>
    api.get('/presets', { params: { category } }),
  get: (id: number) => api.get(`/presets/${id}`),
  create: (data: any) => api.post('/presets', data),
}

// 任务 API
export const jobApi = {
  listGenerations: (projectId?: number, status?: string) =>
    api.get('/jobs/generations', { params: { project_id: projectId, status } }),
  getGeneration: (id: number) => api.get(`/jobs/generations/${id}`),
  listEdits: (assetId?: number, status?: string) =>
    api.get('/jobs/edits', { params: { asset_id: assetId, status } }),
}

