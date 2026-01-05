'use client'

import { useState, useEffect } from 'react'
import { projectApi, assetApi } from '@/lib/api'

interface ABComparisonProps {
  projectId: number
}

export default function ABComparison({ projectId }: ABComparisonProps) {
  const [project, setProject] = useState<any>(null)
  const [selectedA, setSelectedA] = useState<number | null>(null)
  const [selectedB, setSelectedB] = useState<number | null>(null)
  const [sliderValue, setSliderValue] = useState(50)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProject()
  }, [projectId])

  const loadProject = async () => {
    try {
      const res = await projectApi.get(projectId)
      setProject(res.data)
      if (res.data.assets && res.data.assets.length >= 2) {
        setSelectedA(res.data.assets[0].id)
        setSelectedB(res.data.assets[1].id)
      }
    } catch (error) {
      console.error('加载项目失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-center py-8">加载中...</div>
  }

  const assetA = project?.assets?.find((a: any) => a.id === selectedA)
  const assetB = project?.assets?.find((a: any) => a.id === selectedB)

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold mb-4">A/B 对比</h2>

      {project?.assets && project.assets.length >= 2 ? (
        <>
          {/* 选择对比版本 */}
          <div className="grid grid-cols-2 gap-4 mb-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                版本 A
              </label>
              <select
                value={selectedA || ''}
                onChange={(e) => setSelectedA(parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                {project.assets.map((asset: any) => (
                  <option key={asset.id} value={asset.id}>
                    {new Date(asset.created_at).toLocaleString('zh-CN')}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                版本 B
              </label>
              <select
                value={selectedB || ''}
                onChange={(e) => setSelectedB(parseInt(e.target.value))}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg"
              >
                {project.assets.map((asset: any) => (
                  <option key={asset.id} value={asset.id}>
                    {new Date(asset.created_at).toLocaleString('zh-CN')}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* 对比滑块 */}
          {assetA && assetB && (
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                对比滑块: {sliderValue}%
              </label>
              <input
                type="range"
                min="0"
                max="100"
                value={sliderValue}
                onChange={(e) => setSliderValue(parseInt(e.target.value))}
                className="w-full"
              />
            </div>
          )}

          {/* 对比显示 */}
          {assetA && assetB && (
            <div className="relative border rounded-lg overflow-hidden" style={{ height: '600px' }}>
              <div
                className="absolute inset-0 bg-cover bg-center"
                style={{
                  backgroundImage: `url(${assetApi.getImage(assetA.id)})`,
                  clipPath: `inset(0 ${100 - sliderValue}% 0 0)`,
                }}
              />
              <div
                className="absolute inset-0 bg-cover bg-center"
                style={{
                  backgroundImage: `url(${assetApi.getImage(assetB.id)})`,
                  clipPath: `inset(0 0 0 ${sliderValue}%)`,
                }}
              />
              <div
                className="absolute top-0 bottom-0 w-1 bg-red-500 cursor-move"
                style={{ left: `${sliderValue}%` }}
              />
            </div>
          )}
        </>
      ) : (
        <div className="text-center py-8 text-gray-500">
          至少需要两个版本才能进行对比
        </div>
      )}
    </div>
  )
}

