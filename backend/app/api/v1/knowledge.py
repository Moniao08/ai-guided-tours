import os
import json
import tempfile
from typing import List, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.knowledge_service import KnowledgeBaseRetriever

router = APIRouter()

# 知识库检索器实例
_kb_retriever = None

def get_kb_retriever() -> KnowledgeBaseRetriever:
    """获取知识库检索器实例"""
    global _kb_retriever
    if _kb_retriever is None:
        _kb_retriever = KnowledgeBaseRetriever(
            db_path="./chroma_db_scenic",
            model_name="paraphrase-multilingual-MiniLM-L12-v2"
        )
    return _kb_retriever

class KnowledgeItem(BaseModel):
    """知识库条目"""
    id: str
    category: str
    question: str = ""
    question_variants: List[str] = []
    answer: str = ""
    title: str = ""
    content: str = ""
    type: str = "qa"  # "qa" or "knowledge"

class RebuildRequest(BaseModel):
    """重建知识库请求"""
    items: List[KnowledgeItem]

class RebuildResponse(BaseModel):
    """重建知识库响应"""
    success: bool
    message: str
    count: int = 0

@router.post("/rebuild", response_model=RebuildResponse)
async def rebuild_knowledge_base(request: RebuildRequest):
    """
    重建知识库向量索引
    接收知识库条目列表，清空现有索引并重新构建
    """
    try:
        retriever = get_kb_retriever()

        # 获取或创建 collection
        retriever._get_or_create_collection()

        # 清空现有数据
        try:
            retriever.client.delete_collection(name=retriever.collection_name)
            retriever.collection = None
            retriever._get_or_create_collection()
        except Exception:
            pass

        # 转换数据格式
        documents = []
        metadatas = []
        ids = []

        for item in request.items:
            if item.type == "qa":
                # QA 对
                text_to_embed = f"{item.question} {' '.join(item.question_variants)} {item.answer}"
                documents.append(text_to_embed)
                metadatas.append({
                    "type": "qa",
                    "category": item.category,
                    "original_question": item.question,
                    "answer": item.answer,
                    "id": item.id
                })
                ids.append(item.id)
            else:
                # 知识条目
                text_to_embed = f"{item.title} {item.content}"
                documents.append(text_to_embed)
                metadatas.append({
                    "type": "knowledge",
                    "category": item.category,
                    "title": item.title,
                    "content": item.content,
                    "id": item.id
                })
                ids.append(item.id)

        if not documents:
            return RebuildResponse(
                success=False,
                message="没有知识库条目",
                count=0
            )

        # 分批插入
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            end_idx = min(i + batch_size, len(documents))
            batch_docs = documents[i:end_idx]
            batch_metas = metadatas[i:end_idx]
            batch_ids = ids[i:end_idx]

            embeddings = retriever.model.encode(batch_docs).tolist()

            retriever.collection.add(
                embeddings=embeddings,
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids
            )

        return RebuildResponse(
            success=True,
            message=f"知识库重建成功，共导入 {len(documents)} 条",
            count=len(documents)
        )

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"重建知识库失败: {str(e)}")

@router.get("/search")
async def search_knowledge(query: str, top_k: int = 3):
    """
    测试知识库检索
    """
    try:
        retriever = get_kb_retriever()
        results = retriever.search(query, top_k=top_k)
        return {
            "query": query,
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")

@router.get("/status")
async def get_knowledge_status():
    """
    获取知识库状态
    """
    try:
        retriever = get_kb_retriever()
        retriever._get_or_create_collection()
        count = retriever.collection.count()
        return {
            "status": "healthy",
            "total_items": count,
            "collection_name": retriever.collection_name
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }