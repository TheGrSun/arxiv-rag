import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'ArXiv论文检索和分析智能体',
  description: '基于LangChain和RAG的智能论文分析系统',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  )
}
