'use client'

import { useState, useEffect } from 'react'
import { presetApi } from '@/lib/api'
import { useProjectStore } from '@/lib/store'

export default function PresetSelector() {
  const { presets, loadPresets } = useProjectStore()
  const [selectedCategory, setSelectedCategory] = useState<string>('')

  useEffect(() => {
    loadPresets()
  }, [loadPresets])

  const categories = ['road', 'bridge', 'interchange', 'tunnel', 'streetscape']

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold mb-4">预设库</h2>

      {/* 分类筛选 */}
      <div className="mb-4">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setSelectedCategory('')}
            className={`px-3 py-1 text-sm rounded-lg ${
              selectedCategory === ''
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            全部
          </button>
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-3 py-1 text-sm rounded-lg ${
                selectedCategory === cat
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {cat === 'road' ? '道路' :
               cat === 'bridge' ? '桥梁' :
               cat === 'interchange' ? '立交' :
               cat === 'tunnel' ? '隧道' : '街景'}
            </button>
          ))}
        </div>
      </div>

      {/* 预设列表 */}
      <div className="space-y-2 max-h-96 overflow-y-auto">
        {presets
          .filter((p) => !selectedCategory || p.category === selectedCategory)
          .map((preset) => (
            <div
              key={preset.id}
              className="p-3 border rounded-lg hover:bg-gray-50 cursor-pointer"
            >
              <h3 className="font-medium text-sm">{preset.name}</h3>
              {preset.description && (
                <p className="text-xs text-gray-500 mt-1">{preset.description}</p>
              )}
            </div>
          ))}
      </div>
    </div>
  )
}

