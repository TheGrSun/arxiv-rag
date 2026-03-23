'use client'

import { useState } from 'react'

interface Paper {
  arxiv_id: string
  title: string
  authors: string[]
  abstract: string
  published: string
  pdf_url: string
  categories: string[]
}

export default function Home() {
  const [query, setQuery] = useState('')
  const [papers, setPapers] = useState<Paper[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [indexing, setIndexing] = useState<string | null>(null)

  const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8001'

  const handleSearch = async () => {
    if (!query.trim()) return

    setLoading(true)
    setError('')

    try {
      const response = await fetch(`${API_URL}/api/search`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, max_results: 10 }),
      })

      if (!response.ok) throw new Error('搜索失败')

      const data = await response.json()
      setPapers(data.papers || [])
    } catch (err) {
      setError(err instanceof Error ? err.message : '搜索失败，请确保后端服务已启动')
    } finally {
      setLoading(false)
    }
  }

  const handleIndex = async (arxivId: string) => {
    if (!confirm(`确定要索引论文 ${arxivId} 吗？\n这将下载PDF并进行向量化处理，可能需要10-30秒。`)) {
      return
    }

    setIndexing(arxivId)

    try {
      const response = await fetch(`${API_URL}/api/papers/index`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ arxiv_id: arxivId }),
      })

      if (!response.ok) throw new Error('索引失败')

      const data = await response.json()
      alert(`索引成功！处理了 ${data.chunks_indexed} 个文本块，耗时 ${data.time_taken}秒`)
    } catch (err) {
      alert(err instanceof Error ? err.message : '索引失败')
    } finally {
      setIndexing(null)
    }
  }

  return (
    <div className="min-h-screen" style={{ backgroundColor: 'var(--color-bg-secondary)' }}>
      {/* Navigation */}
      <nav className="sticky top-0 z-50 bg-white border-b" style={{ borderColor: 'var(--color-border-light)' }}>
        <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl flex items-center justify-center" style={{ backgroundColor: 'var(--color-action-primary)' }}>
              <span className="text-white text-lg font-semibold">A</span>
            </div>
            <div>
              <h1 className="text-xl font-semibold" style={{ color: 'var(--color-text-primary)', letterSpacing: '-0.01em' }}>
                ArXiv RAG
              </h1>
            </div>
          </div>
          {papers.length > 0 && (
            <span className="text-sm" style={{ color: 'var(--color-text-secondary)' }}>
              {papers.length} 篇论文
            </span>
          )}
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-12">
        {/* Search Section */}
        <div className="mb-12">
          <div className="bg-white rounded-2xl p-8 apple-shadow-card">
            <h2 className="text-3xl font-semibold mb-8" style={{ color: 'var(--color-text-primary)', letterSpacing: '-0.02em' }}>
              搜索学术论文
            </h2>

            <div className="flex gap-3 mb-4">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                placeholder="输入关键词、作者或分类..."
                className="flex-1 h-14 px-5 text-base rounded-xl border-2 focus:outline-none apple-transition-fast"
                style={{
                  borderColor: 'var(--color-border)',
                  color: 'var(--color-text-primary)',
                }}
                onFocus={(e) => e.target.style.borderColor = 'var(--color-action-primary)'}
                onBlur={(e) => e.target.style.borderColor = 'var(--color-border)'}
                disabled={loading}
              />
              <button
                onClick={handleSearch}
                disabled={loading}
                className="h-14 px-8 rounded-xl text-white font-medium text-base apple-transition apple-shadow-button disabled:opacity-50 disabled:cursor-not-allowed"
                style={{ backgroundColor: 'var(--color-action-primary)' }}
                onMouseEnter={(e) => !loading && (e.currentTarget.style.backgroundColor = 'var(--color-action-hover)')}
                onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'var(--color-action-primary)'}
              >
                {loading ? (
                  <span className="flex items-center">
                    <svg className="animate-spin -ml-1 mr-2 h-5 w-5" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3"></circle>
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    搜索中
                  </span>
                ) : '搜索'}
              </button>
            </div>

            <div className="flex flex-wrap gap-2 items-center">
              <span className="text-sm" style={{ color: 'var(--color-text-secondary)' }}>快速搜索：</span>
              {['machine learning', 'transformer', 'cat:cs.AI'].map((term) => (
                <button
                  key={term}
                  onClick={() => setQuery(term)}
                  className="px-3 py-1.5 text-sm rounded-lg apple-transition-fast"
                  style={{
                    backgroundColor: 'var(--color-bg-secondary)',
                    color: 'var(--color-text-primary)'
                  }}
                  onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--color-border-light)'}
                  onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'var(--color-bg-secondary)'}
                >
                  {term}
                </button>
              ))}
            </div>

            {error && (
              <div className="mt-4 p-4 rounded-xl" style={{ backgroundColor: '#fff5f5', border: '1px solid #feb2b2' }}>
                <p className="text-sm" style={{ color: '#c53030' }}>⚠️ {error}</p>
              </div>
            )}
          </div>
        </div>

        {/* Papers List */}
        {papers.length > 0 ? (
          <div className="space-y-4">
            {papers.map((paper) => (
              <div
                key={paper.arxiv_id}
                className="bg-white rounded-2xl p-6 apple-shadow-card apple-transition hover:-translate-y-1 hover:apple-shadow-card-hover"
              >
                <div className="flex justify-between items-start mb-3">
                  <h3 className="text-xl font-semibold flex-1 pr-4" style={{ color: 'var(--color-text-primary)', lineHeight: '1.3' }}>
                    {paper.title}
                  </h3>
                  <span className="px-3 py-1 text-xs font-medium rounded-lg whitespace-nowrap" style={{ backgroundColor: 'var(--color-bg-secondary)', color: 'var(--color-text-secondary)' }}>
                    {paper.arxiv_id}
                  </span>
                </div>

                <div className="flex items-center gap-4 mb-3 text-sm" style={{ color: 'var(--color-text-secondary)' }}>
                  <span className="flex items-center gap-1">
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                    {paper.authors.slice(0, 3).join(', ')}
                    {paper.authors.length > 3 && ` +${paper.authors.length - 3}`}
                  </span>
                  <span className="flex items-center gap-1">
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                    </svg>
                    {new Date(paper.published).toLocaleDateString('zh-CN')}
                  </span>
                </div>

                <p className="text-base leading-relaxed mb-4 line-clamp-3" style={{ color: 'var(--color-text-primary)' }}>
                  {paper.abstract}
                </p>

                <div className="flex flex-wrap gap-2 mb-4">
                  {paper.categories.slice(0, 3).map((cat) => (
                    <span key={cat} className="px-2.5 py-1 text-xs rounded-lg" style={{ backgroundColor: 'var(--color-bg-secondary)', color: 'var(--color-text-secondary)' }}>
                      {cat}
                    </span>
                  ))}
                </div>

                <div className="flex gap-3">
                  <a
                    href={paper.pdf_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="h-10 px-5 rounded-xl text-white text-sm font-medium flex items-center gap-2 apple-transition apple-shadow-button"
                    style={{ backgroundColor: 'var(--color-success)' }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = 'var(--color-success-hover)'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'var(--color-success)'}
                  >
                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                    查看PDF
                  </a>
                  <button
                    onClick={() => handleIndex(paper.arxiv_id)}
                    disabled={indexing === paper.arxiv_id}
                    className="h-10 px-5 rounded-xl text-white text-sm font-medium flex items-center gap-2 apple-transition apple-shadow-button disabled:opacity-50 disabled:cursor-not-allowed"
                    style={{ backgroundColor: 'var(--color-action-primary)' }}
                    onMouseEnter={(e) => indexing !== paper.arxiv_id && (e.currentTarget.style.backgroundColor = 'var(--color-action-hover)')}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'var(--color-action-primary)'}
                  >
                    {indexing === paper.arxiv_id ? (
                      <>
                        <svg className="animate-spin h-4 w-4" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="3"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        索引中
                      </>
                    ) : (
                      <>
                        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 19a2 2 0 01-2-2V7a2 2 0 012-2h4l2 2h4a2 2 0 012 2v1M5 19h14a2 2 0 002-2v-5a2 2 0 00-2-2H9a2 2 0 00-2 2v5a2 2 0 01-2 2z" />
                        </svg>
                        索引论文
                      </>
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>
        ) : !loading && (
          <div className="text-center py-20">
            <div className="inline-block p-8 bg-white rounded-2xl apple-shadow-card">
              <svg className="w-16 h-16 mx-auto mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" style={{ color: 'var(--color-border)' }}>
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <p className="text-base mb-1" style={{ color: 'var(--color-text-secondary)' }}>输入关键词开始搜索论文</p>
              <p className="text-sm" style={{ color: 'var(--color-text-tertiary)' }}>支持关键词、作者名或分类搜索</p>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
