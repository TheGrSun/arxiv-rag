#!/usr/bin/env python3
"""ArXiv RAG 命令行交互界面"""

import os
import sys
import requests
from typing import List, Dict, Optional

API_URL = "http://127.0.0.1:8001"

# ── ANSI 颜色 ────────────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    # 前景色
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    BLUE    = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    GRAY    = "\033[90m"
    # 背景色
    BG_BLUE = "\033[44m"
    BG_CYAN = "\033[46m"

def _supports_color() -> bool:
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()

USE_COLOR = _supports_color()

def c(color: str, text: str) -> str:
    return f"{color}{text}{C.RESET}" if USE_COLOR else text

def bold(text: str) -> str:   return c(C.BOLD, text)
def dim(text: str) -> str:    return c(C.DIM + C.GRAY, text)
def ok(text: str) -> str:     return c(C.GREEN, text)
def warn(text: str) -> str:   return c(C.YELLOW, text)
def err(text: str) -> str:    return c(C.RED, text)
def info(text: str) -> str:   return c(C.CYAN, text)
def hi(text: str) -> str:     return c(C.MAGENTA, text)

# ── 布局工具 ─────────────────────────────────────────────────────────────────

W = 68  # 终端宽度

def line(char="─", w=W):
    print(dim(char * w))

def dline(char="═", w=W):
    print(c(C.CYAN, char * w))

def banner():
    dline()
    title = "  ArXiv RAG  ·  论文检索与智能问答"
    print(c(C.CYAN + C.BOLD, title))
    dline()

def section(title: str):
    print()
    print(c(C.BLUE + C.BOLD, f"  ▌ {title}"))
    line()

def tag(text: str, color=C.CYAN) -> str:
    return c(color, f"[{text}]")

def badge(label: str, value: str, lc=C.GRAY, vc=C.WHITE) -> str:
    return c(lc, label) + " " + c(vc, value)

# ── API 调用 ──────────────────────────────────────────────────────────────────

def api_post(path: str, body: dict, timeout: int = 30) -> Optional[dict]:
    try:
        r = requests.post(f"{API_URL}{path}", json=body, timeout=timeout)
        if r.ok:
            return r.json()
        print(f"\n  {err('✗ 请求失败')} {r.status_code}: {r.text[:200]}")
    except requests.exceptions.Timeout:
        print(f"\n  {err('✗ 请求超时')}，请稍后重试")
    except requests.exceptions.ConnectionError:
        print(f"\n  {err('✗ 无法连接后端服务')} (127.0.0.1:8001)")
    except Exception as e:
        print(f"\n  {err('✗ 错误:')} {e}")
    return None

def api_get(path: str, timeout: int = 10) -> Optional[dict]:
    try:
        r = requests.get(f"{API_URL}{path}", timeout=timeout)
        if r.ok:
            return r.json()
    except Exception:
        pass
    return None

# ── 功能函数 ──────────────────────────────────────────────────────────────────

def search_papers(query: str, max_results: int = 10) -> List[Dict]:
    print(f"\n  {info('⟳')} 正在搜索 {bold(query)} ...")
    data = api_post("/api/search", {"query": query, "max_results": max_results}, timeout=30)
    if not data:
        return []

    papers = data.get("papers", [])
    if not papers:
        print(f"\n  {warn('⚠')} 未找到相关论文")
        return []

    section(f"搜索结果  ·  共 {len(papers)} 篇")
    for i, p in enumerate(papers, 1):
        authors = p["authors"][:2]
        authors_str = ", ".join(authors) + ("..." if len(p["authors"]) > 2 else "")
        abstract = p["abstract"][:110] + ("…" if len(p["abstract"]) > 110 else "")
        date = p["published"][:10]
        cats = " · ".join(p["categories"][:3])

        num  = c(C.CYAN + C.BOLD, f"  [{i}]")
        titl = bold(p["title"])
        print(f"\n{num} {titl}")
        print(f"       {dim(p['arxiv_id'])}  {dim('|')}  {dim(date)}  {dim('|')}  {dim(authors_str)}")
        print(f"       {dim(cats)}")
        print(f"       {c(C.GRAY, abstract)}")

    line()
    print(f"  {dim('输入 [编号] 查看详情 · use <编号> 选择论文 · index <id> 索引论文')}")
    return papers


def show_paper(paper: Dict):
    section("论文详情")
    print(f"\n  {bold(paper['title'])}\n")
    print(f"  {badge('ArXiv ID', paper['arxiv_id'], C.GRAY, C.CYAN)}")
    print(f"  {badge('发布日期', paper['published'][:10])}")
    print(f"  {badge('分类',     ', '.join(paper['categories'][:4]))}")
    print(f"  {badge('作者',     ', '.join(paper['authors']))}")
    print(f"  {badge('PDF',      paper['pdf_url'], C.GRAY, C.BLUE)}")
    print()
    line()
    print(f"\n{c(C.GRAY, paper['abstract'])}\n")
    line()


def index_paper(arxiv_id: str) -> bool:
    print(f"\n  {info('⟳')} 正在索引 {bold(arxiv_id)}")
    print(f"  {dim('下载 PDF 并向量化，约 10-60 秒...')}")
    data = api_post("/api/papers/index", {"arxiv_id": arxiv_id}, timeout=180)
    if data:
        chunks  = data.get("chunks_indexed", 0)
        elapsed = data.get("time_taken", 0)
        print(f"\n  {ok('✓ 索引完成')}  {dim('·')}  {info(str(chunks) + ' 个文本块')}  {dim('·')}  {dim(f'{elapsed:.1f}s')}")
        return True
    return False


def ask_question(question: str, paper_id: str):
    print(f"\n  {info('⟳')} 检索中...  {dim(paper_id)}")
    data = api_post("/api/chat", {"paper_id": paper_id, "question": question}, timeout=180)
    if not data:
        return
    answer = data.get("answer", "（无回答）")
    chunks = data.get("retrieved_chunks", 0)
    section(f"回答  ·  {dim(f'检索 {chunks} 块')}")
    print()
    print(answer)
    print()
    line()

# ── 帮助 ──────────────────────────────────────────────────────────────────────

def print_help():
    section("命令速查")
    groups = [
        ("搜索与浏览", [
            ("search <关键词>",          "搜索论文（别名 s）"),
            ("<编号>",                    "查看第 N 篇论文详情"),
            ("use <编号 | arxiv_id>",     "将论文设为当前对话论文"),
            ("paper",                     "显示当前论文信息"),
        ]),
        ("索引与问答", [
            ("index <arxiv_id>",         "下载并向量化索引论文（别名 i）"),
            ("ask <问题>",               "对当前论文提问（别名 a）"),
            ("ask <arxiv_id> | <问题>",  "对指定论文提问"),
        ]),
        ("界面操作", [
            ("clear / cls",              "清屏"),
            ("back",                     "取消选中当前论文"),
            ("help / ?",                 "显示此帮助"),
            ("exit / quit / q",          "退出"),
        ]),
    ]
    for group_name, cmds in groups:
        print(f"\n  {c(C.YELLOW + C.BOLD, group_name)}")
        for cmd, desc in cmds:
            print(f"    {c(C.CYAN, cmd):<42}{dim(desc)}")
    print()
    line()
    print(f"  {dim('示例:')}")
    print(f"    {c(C.GREEN, '>>> search')} attention is all you need")
    print(f"    {c(C.GREEN, '>>> use')} 1")
    print(f"    {c(C.GREEN, '>>> index')} 1706.03762")
    print(f"    {c(C.GREEN, '>>> ask')} 这篇论文的核心贡献是什么？")
    line()

# ── 主循环 ────────────────────────────────────────────────────────────────────

def main():
    # Windows 终端启用 ANSI
    if os.name == "nt":
        os.system("")

    clear_screen = lambda: os.system("cls" if os.name == "nt" else "clear")
    clear_screen()
    banner()

    status = api_get("/", timeout=5)
    if status is not None:
        print(f"  {ok('✓')} 后端服务已连接  {dim('127.0.0.1:8001')}")
    else:
        print(f"  {warn('⚠')} 后端服务未连接，请先启动")
    print(f"  {dim('输入 help 或 ? 查看命令')}\n")

    last_papers: List[Dict] = []
    current_paper_id: Optional[str] = None
    current_paper_title: Optional[str] = None

    while True:
        try:
            if current_paper_id:
                short = (current_paper_title[:22] + "…") if current_paper_title and len(current_paper_title) > 22 else (current_paper_title or current_paper_id)
                prompt = f"{c(C.CYAN, short)} {c(C.GRAY, '>>>')} "
            else:
                prompt = f"{c(C.GRAY, '>>>')} "

            cmd = input(prompt).strip()
            if not cmd:
                continue

            # 纯数字 → 查看搜索结果详情
            if cmd.isdigit():
                idx = int(cmd) - 1
                if last_papers and 0 <= idx < len(last_papers):
                    show_paper(last_papers[idx])
                else:
                    print(f"  {warn('⚠')} 请先执行 search，或编号超出范围")
                continue

            parts   = cmd.split(maxsplit=1)
            command = parts[0].lower()
            args    = parts[1].strip() if len(parts) > 1 else ""

            # ── 命令分发 ──────────────────────────────────────────────────

            if command in ("exit", "quit", "q"):
                print(f"\n  {ok('再见！')}\n")
                break

            elif command in ("help", "?"):
                print_help()

            elif command in ("clear", "cls"):
                clear_screen()
                banner()
                if current_paper_id:
                    print(f"  {info('●')} 当前论文: {bold(current_paper_id)}  {dim(current_paper_title or '')}")
                print()

            elif command == "back":
                if current_paper_id:
                    print(f"\n  {ok('✓')} 已取消选中: {current_paper_id}")
                    current_paper_id = None
                    current_paper_title = None
                else:
                    print(f"  {dim('当前未选中任何论文')}")

            elif command == "paper":
                if current_paper_id:
                    paper = next((p for p in last_papers if p["arxiv_id"] == current_paper_id), None)
                    if paper:
                        show_paper(paper)
                    else:
                        print(f"\n  当前论文: {bold(current_paper_id)}")
                else:
                    print(f"  {warn('⚠')} 未选中论文，使用 {info('use <编号|arxiv_id>')} 选择")

            elif command in ("search", "s"):
                if not args:
                    print(f"  用法: {info('search <关键词>')}"); continue
                last_papers = search_papers(args)

            elif command == "use":
                if not args:
                    print(f"  用法: {info('use <编号>')}  或  {info('use <arxiv_id>')}"); continue
                paper = None
                if args.isdigit():
                    idx = int(args) - 1
                    if last_papers and 0 <= idx < len(last_papers):
                        paper = last_papers[idx]
                else:
                    paper = next((p for p in last_papers if p["arxiv_id"] == args), None)
                    if not paper:
                        current_paper_id    = args
                        current_paper_title = None
                        print(f"\n  {ok('✓')} 已选中: {bold(args)}")
                        print(f"  {dim('如未索引请先执行 index ' + args)}")
                        continue
                if paper:
                    current_paper_id    = paper["arxiv_id"]
                    current_paper_title = paper["title"]
                    print(f"\n  {ok('✓')} 已选中: {bold(current_paper_id)}")
                    print(f"  {dim(current_paper_title)}")
                    print(f"  {dim('如未索引请先执行 index ' + current_paper_id)}")
                else:
                    print(f"  {warn('⚠')} 未找到，请先 search 或直接输入 arxiv_id")

            elif command in ("index", "i"):
                if not args:
                    print(f"  用法: {info('index <arxiv_id>')}"); continue
                if index_paper(args):
                    current_paper_id = args
                    paper = next((p for p in last_papers if p["arxiv_id"] == args), None)
                    current_paper_title = paper["title"] if paper else None
                    print(f"  {dim('当前论文已设为: ' + current_paper_id)}")

            elif command in ("ask", "a"):
                if not args:
                    print(f"  用法: {info('ask <问题>')}  或  {info('ask <arxiv_id> | <问题>')}"); continue
                if " | " in args:
                    pid, question = args.split(" | ", 1)
                    ask_question(question.strip(), pid.strip())
                elif current_paper_id:
                    ask_question(args, current_paper_id)
                else:
                    print(f"  {warn('⚠')} 请先用 {info('use')} / {info('index')} 选择论文")
                    print(f"  或使用格式: {info('ask <arxiv_id> | <问题>')}")

            else:
                print(f"  {err('✗')} 未知命令: {command}  {dim('（输入 help 查看命令列表）')}")

        except KeyboardInterrupt:
            print(f"\n\n  {ok('再见！')}\n")
            break
        except EOFError:
            break
        except Exception as e:
            print(f"\n  {err('[异常]')} {e}")


if __name__ == "__main__":
    main()
