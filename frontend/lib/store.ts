/**
 * Zustand 状态管理
 */
import { create } from 'zustand'
import { projectApi, presetApi } from './api'

export interface Project {
  id: number
  name: string
  description?: string
  metadata?: any
  created_at: string
  updated_at?: string
}

export interface Preset {
  id: number
  name: string
  category: string
  description?: string
  prompt_template: string
  negative_prompt?: string
  default_params: any
  tags?: string[]
}

interface ProjectStore {
  projects: Project[]
  presets: Preset[]
  currentProject: Project | null
  loading: boolean
  loadProjects: () => Promise<void>
  loadPresets: (category?: string) => Promise<void>
  setCurrentProject: (project: Project | null) => void
  addProject: (project: Project) => void
  updateProject: (id: number, project: Partial<Project>) => void
  removeProject: (id: number) => void
}

export const useProjectStore = create<ProjectStore>((set, get) => ({
  projects: [],
  presets: [],
  currentProject: null,
  loading: false,

  loadProjects: async () => {
    set({ loading: true })
    try {
      const res = await projectApi.list()
      set({ projects: res.data, loading: false })
    } catch (error) {
      console.error('加载项目失败:', error)
      set({ loading: false })
    }
  },

  loadPresets: async (category?: string) => {
    try {
      const res = await presetApi.list(category)
      set({ presets: res.data })
    } catch (error) {
      console.error('加载预设失败:', error)
    }
  },

  setCurrentProject: (project) => set({ currentProject: project }),

  addProject: (project) =>
    set((state) => ({ projects: [...state.projects, project] })),

  updateProject: (id, updates) =>
    set((state) => ({
      projects: state.projects.map((p) =>
        p.id === id ? { ...p, ...updates } : p
      ),
    })),

  removeProject: (id) =>
    set((state) => ({
      projects: state.projects.filter((p) => p.id !== id),
    })),
}))

