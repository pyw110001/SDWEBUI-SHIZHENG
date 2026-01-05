'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { useProjectStore } from '@/lib/store'
import { api } from '@/lib/api'

export default function Home() {
  const { projects, loadProjects } = useProjectStore()
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadProjects().finally(() => setLoading(false))
  }, [loadProjects])

  return (
    <div className="min-h-screen bg-gray-50">
      <nav className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between h-16">
            <div className="flex items-center">
              <h1 className="text-xl font-bold text-gray-900">市政 AI 生图工具</h1>
            </div>
            <div className="flex items-center space-x-4">
              <Link
                href="/projects/new"
                className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
              >
                新建项目
              </Link>
            </div>
          </div>
        </div>
      </nav>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="mb-6">
          <h2 className="text-2xl font-semibold text-gray-900">项目列表</h2>
          <p className="mt-1 text-sm text-gray-500">管理您的市政设计项目</p>
        </div>

        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            <p className="mt-2 text-gray-500">加载中...</p>
          </div>
        ) : projects.length === 0 ? (
          <div className="text-center py-12 bg-white rounded-lg shadow">
            <p className="text-gray-500 mb-4">还没有项目</p>
            <Link
              href="/projects/new"
              className="inline-block px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700"
            >
              创建第一个项目
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {projects.map((project) => (
              <Link
                key={project.id}
                href={`/projects/${project.id}`}
                className="block bg-white rounded-lg shadow hover:shadow-md transition-shadow p-6"
              >
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {project.name}
                </h3>
                {project.description && (
                  <p className="text-sm text-gray-500 mb-4 line-clamp-2">
                    {project.description}
                  </p>
                )}
                <div className="text-xs text-gray-400">
                  {new Date(project.created_at).toLocaleDateString('zh-CN')}
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </div>
  )
}

