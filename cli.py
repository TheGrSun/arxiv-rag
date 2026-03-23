#!/usr/bin/env python3
"""
ArXiv RAG 命令行交互界面
"""

import requests
import json
from typing import List, Dict

API_URL = "http://127.0.0.1:8001"

def print_separator(char="=", length=60):
    """打印分隔线"""
    print(char * length)

def search_papers(query: str, max_results: int = 10) -> List[Dict]:
    """搜索论文"""
    try:
        response = requests.post(
            f"{API_URL}/api/search",
            json={"query": query, "max_results": max_results},
            timeout=30
        )
        if response.ok:
            data = response.json()
            papers = data.get("papers", [])

            if not papers:
                print("\n未找到相关论文。")
                return []

            print(f"\n找到 {len(papers)} 篇论文：\n")
            print_separator("-")

            for i, paper in enumerate(papers, 1):
                print(f"\n{i}. {paper['title']}")
                print(f"   ArXiv ID: {paper['arxiv_id']}")
                authors = paper['authors'][:3]
                if len(paper['authors']) > 3:
                    authors_str = ', '.join(authors) + f" 等 {len(paper['authors'])} 位作者"
                else:
                    authors_str = ', '.join(authors)
                print(f"   作者: {authors_str}")
                print(f"   发布日期: {paper['published']}")
                print(f"   分类: {', '.join(paper['categories'][:3])}")

                # 显示摘要的前150个字符
                abstract = paper['abstract']
                if len(abstract) > 150:
                    abstract = abstract[:150] + "..."
                print(f"   摘要: {abstract}")

            print_separator("-")
            return papers
        else:
            print(f"\n搜索失败: {response.status_code} - {response.text}")
            return []
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到后端服务。请确保后端服务已启动（端口8001）。")
        return []
    except Exception as e:
        print(f"\n错误: {e}")
        return []

def show_paper(papers: List[Dict], index_or_id: str):
    """显示论文详情"""
    paper = None

    # 尝试作为索引号
    try:
        idx = int(index_or_id) - 1
        if 0 <= idx < len(papers):
            paper = papers[idx]
    except ValueError:
        # 尝试作为ArXiv ID
        for p in papers:
            if p['arxiv_id'] == index_or_id:
                paper = p
                break

    if not paper:
        print(f"\n未找到论文: {index_or_id}")
        print("提示: 使用论文编号（1, 2, 3...）或ArXiv ID")
        return

    print("\n")
    print_separator("=")
    print(f"标题: {paper['title']}")
    print_separator("=")
    print(f"\nArXiv ID: {paper['arxiv_id']}")
    print(f"发布日期: {paper['published']}")
    print(f"PDF链接: {paper['pdf_url']}")
    print(f"\n作者: {', '.join(paper['authors'])}")
    print(f"\n分类: {', '.join(paper['categories'])}")
    print(f"\n摘要:\n{paper['abstract']}")
    print_separator("=")

def index_paper(arxiv_id: str):
    """索引论文"""
    print(f"\n正在索引论文 {arxiv_id}...")
    print("这将下载PDF并进行向量化处理，可能需要10-30秒...")

    try:
        response = requests.post(
            f"{API_URL}/api/papers/index",
            json={"arxiv_id": arxiv_id},
            timeout=60
        )
        if response.ok:
            data = response.json()
            print(f"\n✓ 索引成功！")
            print(f"  处理了 {data.get('chunks_indexed', 0)} 个文本块")
            print(f"  耗时 {data.get('time_taken', 0):.2f} 秒")
        else:
            print(f"\n✗ 索引失败: {response.status_code} - {response.text}")
    except requests.exceptions.Timeout:
        print("\n✗ 索引超时。请稍后重试。")
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到后端服务。")
    except Exception as e:
        print(f"\n错误: {e}")

def ask_question(question: str):
    """RAG问答"""
    print(f"\n正在回答问题: {question}")
    print("正在思考...")

    try:
        response = requests.post(
            f"{API_URL}/api/chat",
            json={"question": question},
            timeout=60
        )
        if response.ok:
            data = response.json()
            answer = data.get("answer", "")
            sources = data.get("sources", [])

            print("\n回答:")
            print_separator("-")
            print(answer)

            if sources:
                print("\n参考来源:")
                for source in sources:
                    print(f"  - {source}")
            print_separator("-")
        else:
            print(f"\n问答失败: {response.status_code} - {response.text}")
    except requests.exceptions.ConnectionError:
        print("\n错误: 无法连接到后端服务。")
    except Exception as e:
        print(f"\n错误: {e}")

def print_help():
    """打印帮助信息"""
    print("\n可用命令：")
    print("  search <query>           - 搜索论文")
    print("  show <编号|arxiv_id>     - 显示论文详情")
    print("  index <arxiv_id>         - 索引论文（用于RAG）")
    print("  ask <question>           - RAG问答")
    print("  help                     - 显示帮助")
    print("  exit / quit              - 退出")
    print("\n示例：")
    print("  >>> search machine learning")
    print("  >>> show 1")
    print("  >>> index 2301.07041")
    print("  >>> ask 什么是transformer？")
    print()

def main():
    """主函数"""
    print_separator("=")
    print("ArXiv RAG 命令行交互界面")
    print_separator("=")
    print("\n提示: 输入 'help' 查看可用命令")

    # 检查后端服务是否可用
    try:
        response = requests.get(f"{API_URL}/", timeout=5)
        print("✓ 后端服务已连接")
    except:
        print("⚠ 警告: 无法连接到后端服务（http://127.0.0.1:8001）")
        print("   请确保后端服务已启动")

    print()

    last_papers = []

    while True:
        try:
            cmd = input(">>> ").strip()

            if not cmd:
                continue

            if cmd.lower() in ["exit", "quit"]:
                print("\n再见！")
                break

            if cmd.lower() == "help":
                print_help()
                continue

            parts = cmd.split(maxsplit=1)
            command = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""

            if command == "search":
                if not args:
                    print("\n请提供搜索关键词")
                    print("示例: search machine learning")
                    continue
                last_papers = search_papers(args)

            elif command == "show":
                if not args:
                    print("\n请提供论文编号或ArXiv ID")
                    print("示例: show 1  或  show 2301.07041")
                    continue
                if not last_papers:
                    print("\n请先搜索论文")
                    continue
                show_paper(last_papers, args)

            elif command == "index":
                if not args:
                    print("\n请提供ArXiv ID")
                    print("示例: index 2301.07041")
                    continue
                index_paper(args)

            elif command == "ask":
                if not args:
                    print("\n请提供问题")
                    print("示例: ask 什么是transformer？")
                    continue
                ask_question(args)

            else:
                print(f"\n未知命令: {command}")
                print("输入 'help' 查看可用命令")

        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n错误: {e}")

if __name__ == "__main__":
    main()
