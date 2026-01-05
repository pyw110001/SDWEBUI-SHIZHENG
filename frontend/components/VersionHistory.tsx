'use client'

import { useState, useEffect } from 'react'
import { projectApi, assetApi } from '@/lib/api'

interface VersionHistoryProps {
  projectId: number
}

export default function VersionHistory({ projectId }: VersionHistoryProps) {
  const [project, setProject] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProject()
  }, [projectId])

  const loadProject = async () => {
    try {
      const res = await projectApi.get(projectId)
      setProject(res.data)
    } catch (error) {
      console.error('加载项目失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-8">加载中...</div>
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold mb-4">历史版本</h2>

      {project?.assets && project.assets.length > 0 ? (
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
          {project.assets.map((asset: any) => (
            <div key={asset.id} className="border rounded-lg overflow-hidden">
              <img
                src={assetApi.getImage(asset.id)}
                alt={`版本 ${asset.id}`}
                className="w-full h-48 object-cover"
              />
              <div className="p-3">
                <p className="text-xs text-gray-500">
                  {new Date(asset.created_at).toLocaleString('zh-CN')}
                </p>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-8 text-gray-500">
          还没有生成记录
        </div>
      )}
    </div>
  )
}

