'use client'

import { useState, useEffect } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { projectApi } from '@/lib/api'
import { useProjectStore } from '@/lib/store'
import CanvasEditor from '@/components/CanvasEditor'
import PresetSelector from '@/components/PresetSelector'
import VersionHistory from '@/components/VersionHistory'
import ABComparison from '@/components/ABComparison'

export default function ProjectPage() {
  const params = useParams()
  const router = useRouter()
  const projectId = parseInt(params.id as string)
  const { setCurrentProject } = useProjectStore()
  const [project, setProject] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState<'workspace' | 'history' | 'compare'>('workspace')

  useEffect(() => {
    loadProject()
  }, [projectId])

  const loadProject = async () => {
    try {
      const res = await projectApi.get(projectId)
      setProject(res.data)
      setCurrentProject(res.data)
    } catch (error) {
      console.error('加载项目失败:', error)
      router.push('/')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          <p className="mt-2 text-gray-500">加载中...</p>
        </div>
      </div>
    )
  }

  if (!project) {
    return null
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <button
                onClick={() => router.push('/')}
                className="mr-4 text-gray-500 hover:text-gray-700"
              >
                ← 返回
              </button>
              <h1 className="text-xl font-bold text-gray-900">{project.name}</h1>
            </div>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        {/* 标签页 */}
        <div className="bg-white rounded-lg shadow mb-4">
          <div className="border-b border-gray-200">
            <nav className="flex -mb-px">
              <button
                onClick={() => setActiveTab('workspace')}
                className={`px-6 py-3 text-sm font-medium border-b-2 ${
                  activeTab === 'workspace'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                工作台
              </button>
              <button
                onClick={() => setActiveTab('history')}
                className={`px-6 py-3 text-sm font-medium border-b-2 ${
                  activeTab === 'history'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                历史版本
              </button>
              <button
                onClick={() => setActiveTab('compare')}
                className={`px-6 py-3 text-sm font-medium border-b-2 ${
                  activeTab === 'compare'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                A/B 对比
              </button>
            </nav>
          </div>
        </div>

        {/* 内容区域 */}
        {activeTab === 'workspace' && (
          <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
            <div className="lg:col-span-3">
              <CanvasEditor projectId={projectId} />
            </div>
            <div className="lg:col-span-1">
              <PresetSelector />
            </div>
          </div>
        )}

        {activeTab === 'history' && (
          <VersionHistory projectId={projectId} />
        )}

        {activeTab === 'compare' && (
          <ABComparison projectId={projectId} />
        )}
      </div>
    </div>
  )
}

