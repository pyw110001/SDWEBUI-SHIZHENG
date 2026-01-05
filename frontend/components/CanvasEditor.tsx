'use client'

import { useState, useRef, useCallback, useEffect } from 'react'
import { Stage, Layer, Image as KonvaImage, Line } from 'react-konva'
import { generateApi, editApi, assetApi } from '@/lib/api'

interface CanvasEditorProps {
  projectId: number
}

export default function CanvasEditor({ projectId }: CanvasEditorProps) {
  const [inputImage, setInputImage] = useState<File | null>(null)
  const [inputImageUrl, setInputImageUrl] = useState<string | null>(null)
  const [maskLines, setMaskLines] = useState<any[]>([])
  const [isDrawing, setIsDrawing] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)
  const [outputImageUrl, setOutputImageUrl] = useState<string | null>(null)
  const [prompt, setPrompt] = useState('')
  const [negativePrompt, setNegativePrompt] = useState('')
  const [mode, setMode] = useState<'strict_layout' | 'visual_first'>('visual_first')
  const stageRef = useRef<any>(null)

  const [image, setImage] = useState<HTMLImageElement | null>(null)

  useEffect(() => {
    if (inputImageUrl) {
      const img = new Image()
      img.crossOrigin = 'anonymous'
      img.src = inputImageUrl
      img.onload = () => setImage(img)
      img.onerror = () => {
        console.error('图片加载失败')
        setImage(null)
      }
    } else {
      setImage(null)
    }
  }, [inputImageUrl])

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setInputImage(file)
      setInputImageUrl(URL.createObjectURL(file))
      setMaskLines([])
      setOutputImageUrl(null)
    }
  }

  const handleMouseDown = useCallback((e: any) => {
    const pos = e.target.getStage().getPointerPosition()
    setIsDrawing(true)
    setMaskLines([...maskLines, { points: [pos.x, pos.y], tool: 'brush' }])
  }, [maskLines])

  const handleMouseMove = useCallback((e: any) => {
    if (!isDrawing) return
    const stage = e.target.getStage()
    const point = stage.getPointerPosition()
    const lastLine = maskLines[maskLines.length - 1]
    lastLine.points = lastLine.points.concat([point.x, point.y])
    setMaskLines([...maskLines.slice(0, -1), lastLine])
  }, [isDrawing, maskLines])

  const handleMouseUp = useCallback(() => {
    setIsDrawing(false)
  }, [])

  const handleGenerate = async () => {
    if (!inputImage || !prompt.trim()) {
      alert('请上传图片并输入提示词')
      return
    }

    setIsGenerating(true)
    try {
      const formData = new FormData()
      formData.append('project_id', projectId.toString())
      formData.append('input_image', inputImage)
      formData.append('prompt', prompt)
      formData.append('negative_prompt', negativePrompt)
      formData.append('mode', mode)
      formData.append('width', '1024')
      formData.append('height', '1024')
      formData.append('num_inference_steps', '20')
      formData.append('guidance_scale', '7.5')
      formData.append('denoise_strength', mode === 'strict_layout' ? '0.4' : '0.75')

      const res = await generateApi.img2img(formData)
      if (res.data.success) {
        const imageUrl = assetApi.getImage(res.data.asset_id)
        setOutputImageUrl(imageUrl)
      }
    } catch (error) {
      console.error('生成失败:', error)
      alert('生成失败，请重试')
    } finally {
      setIsGenerating(false)
    }
  }

  const handleEdit = async () => {
    if (!inputImage || !prompt.trim() || maskLines.length === 0) {
      alert('请上传图片、输入提示词并绘制 mask')
      return
    }

    setIsGenerating(true)
    try {
      // 创建 mask 图片
      const stage = stageRef.current
      const maskDataUrl = stage.toDataURL()
      
      // 转换为 File
      const maskBlob = await fetch(maskDataUrl).then(r => r.blob())
      const maskFile = new File([maskBlob], 'mask.png', { type: 'image/png' })

      const formData = new FormData()
      formData.append('asset_id', '1') // 需要从当前资产获取
      formData.append('base_image', inputImage)
      formData.append('mask_image', maskFile)
      formData.append('prompt', prompt)
      formData.append('negative_prompt', negativePrompt)
      formData.append('strength', '0.75')

      const res = await editApi.inpaint(formData)
      if (res.data.success) {
        const imageUrl = assetApi.getImage(res.data.asset_id)
        setOutputImageUrl(imageUrl)
      }
    } catch (error) {
      console.error('编辑失败:', error)
      alert('编辑失败，请重试')
    } finally {
      setIsGenerating(false)
    }
  }

  const clearMask = () => {
    setMaskLines([])
  }

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h2 className="text-lg font-semibold mb-4">画布编辑器</h2>

      {/* 上传区域 */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          上传输入图片
        </label>
        <input
          type="file"
          accept="image/*"
          onChange={handleImageUpload}
          className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-primary-50 file:text-primary-700 hover:file:bg-primary-100"
        />
      </div>

      {/* 画布 */}
      {inputImageUrl && (
        <div className="mb-4 border rounded-lg overflow-hidden">
          <Stage
            ref={stageRef}
            width={1024}
            height={768}
            onMouseDown={handleMouseDown}
            onMouseMove={handleMouseMove}
            onMouseUp={handleMouseUp}
          >
            <Layer>
              <KonvaImage image={image} width={1024} height={768} />
              {maskLines.map((line, i) => (
                <Line
                  key={i}
                  points={line.points}
                  stroke="#ff0000"
                  strokeWidth={10}
                  tension={0.5}
                  lineCap="round"
                  lineJoin="round"
                  globalCompositeOperation="source-over"
                />
              ))}
            </Layer>
          </Stage>
        </div>
      )}

      {/* 提示词输入 */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          提示词 *
        </label>
        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          rows={3}
          placeholder="描述您想要生成的效果..."
        />
      </div>

      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          负面提示词
        </label>
        <textarea
          value={negativePrompt}
          onChange={(e) => setNegativePrompt(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          rows={2}
          placeholder="不想要的内容..."
        />
      </div>

      {/* 模式选择 */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          生成模式
        </label>
        <div className="flex space-x-4">
          <label className="flex items-center">
            <input
              type="radio"
              value="strict_layout"
              checked={mode === 'strict_layout'}
              onChange={(e) => setMode(e.target.value as any)}
              className="mr-2"
            />
            <span>严格布局（保几何）</span>
          </label>
          <label className="flex items-center">
            <input
              type="radio"
              value="visual_first"
              checked={mode === 'visual_first'}
              onChange={(e) => setMode(e.target.value as any)}
              className="mr-2"
            />
            <span>视觉优先（更自由）</span>
          </label>
        </div>
      </div>

      {/* 操作按钮 */}
      <div className="flex space-x-4">
        <button
          onClick={handleGenerate}
          disabled={isGenerating || !inputImage || !prompt.trim()}
          className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50"
        >
          {isGenerating ? '生成中...' : '生成图片'}
        </button>
        <button
          onClick={handleEdit}
          disabled={isGenerating || !inputImage || maskLines.length === 0}
          className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
        >
          局部编辑
        </button>
        <button
          onClick={clearMask}
          className="px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50"
        >
          清除 Mask
        </button>
      </div>

      {/* 输出图片 */}
      {outputImageUrl && (
        <div className="mt-4">
          <h3 className="text-sm font-medium text-gray-700 mb-2">生成结果</h3>
          <img src={outputImageUrl} alt="输出" className="max-w-full rounded-lg border" />
        </div>
      )}
    </div>
  )
}

