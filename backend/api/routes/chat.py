"""
问答路由
处理AI问答相关的API请求
"""

import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse

from api.models import ChatRequest, ChatResponse
from agents import qa_graph, create_initial_state

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    论文问答（非流式）

    Args:
        request: 问答请求

    Returns:
        问答结果
    """
    logger.info(f"收到问答请求: {request.paper_id} - {request.question}")

    try:
        # 创建初始状态
        initial_state = create_initial_state(query="")
        initial_state["selected_paper_id"] = request.paper_id
        initial_state["question"] = request.question

        # 执行问答工作流
        result = qa_graph.invoke(initial_state)

        # 检查是否有错误
        if result.get("error"):
            raise HTTPException(status_code=500, detail=result["error"])

        return ChatResponse(
            answer=result.get("answer", ""),
            paper_id=request.paper_id,
            question=request.question,
            retrieved_chunks=len(result.get("retrieved_docs", [])),
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"问答失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")


@router.get("/chat/stream")
async def chat_stream(paper_id: str, question: str):
    """
    论文问答（流式）

    Args:
        paper_id: 论文ID
        question: 问题

    Returns:
        SSE流式响应
    """
    logger.info(f"收到流式问答请求: {paper_id} - {question}")

    async def event_generator():
        try:
            # 创建初始状态
            initial_state = create_initial_state(query="")
            initial_state["selected_paper_id"] = paper_id
            initial_state["question"] = question

            # 流式执行问答工作流
            async for event in qa_graph.astream(initial_state):
                # 发送状态更新
                if "retrieve" in event:
                    yield {
                        "event": "status",
                        "data": {"status": "retrieving", "message": "正在检索相关内容..."},
                    }

                if "generate" in event:
                    yield {
                        "event": "status",
                        "data": {"status": "generating", "message": "正在生成答案..."},
                    }

                    # 如果有答案，发送答案
                    if event["generate"].get("answer"):
                        answer = event["generate"]["answer"]
                        # 模拟流式输出（按字符发送）
                        for char in answer:
                            yield {"event": "token", "data": {"content": char}}

            # 发送完成信号
            yield {"event": "done", "data": {}}

        except Exception as e:
            logger.error(f"流式问答失败: {str(e)}")
            yield {"event": "error", "data": {"error": str(e)}}

    return EventSourceResponse(event_generator())
