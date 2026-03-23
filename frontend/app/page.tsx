'use client'

import { useState } from 'react'

export default function Home() {
  const [query, setQuery] = useState('')
  const [papers, setPapers] = useState<any[]>([])
  const [loading, setLoading] = useState(false)

  const handleSearch = async () => {
    if (!query.trim()) return

    setLoading(true)
    try {
      const response = await fetch('http://127.0.0.1:8000/api/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, max_results: 10 }),
      })
      const data = await response.json()
      setPapers(data.papers || [])
    } catch (error) {
      console.error('搜索失败:', error)
      alert('搜索失败，请确保后端服务已启动')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen p-8 bg-gray-50">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-4xl font-bold text-center mb-8">
          ArXiv论文检索和分析智能体
        </h1>

        {/* 搜索框 */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <div className="flex gap-4">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
              placeholder="输入关键词搜索论文..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={handleSearch}
              disabled={loading}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
            >
              {loading ? '搜索中...' : '搜索'}
            </button>
          </div>
          <p className="text-sm text-gray-500 mt-2">
            提示: 支持关键词搜索，如 "machine learning" 或 "cat:cs.AI"
          </p>
        </div>

        {/* 论文列表 */}
        <div className="space-y-4">
          {papers.map((paper) => (
            <div key={paper.arxiv_id} className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-xl font-semibold mb-2">{paper.title}</h2>
              <p className="text-sm text-gray-600 mb-2">
                作者: {paper.authors.join(', ')}
              </p>
              <p className="text-sm text-gray-500 mb-3">
                发布日期: {new Date(paper.published).toLocaleDateString('zh-CN')}
              </p>
              <p className="text-gray-700 mb-4 line-clamp-3">{paper.abstract}</p>
              <div className="flex gap-2">
                <a
                  href={paper.pdf_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
                >
                  查看PDF
                </a>
                <button
                  onClick={() => alert('索引功能开发中...')}
                  className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
                >
                  索引论文
                </button>
              </div>
            </div>
          ))}
        </div>

        {papers.length === 0 && !loading && (
          <div className="text-center text-gray-500 mt-12">
            <p className="text-lg">输入关键词开始搜索论文</p>
          </div>
        )}
      </div>
    </main>
  )
}
