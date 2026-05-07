import os
import json
from pathlib import Path
from typing import List, Dict, Any


class EcommerceRAG:
    """
    安全版 RAG：
    1. 不在接口请求时加载 BGE-M3，避免 Mac 上出现 segmentation fault。
    2. 直接读取 storage/faiss/chunks.json。
    3. 用关键词重叠做轻量检索，先保证项目链路稳定跑通。
    """

    def __init__(
        self,
        index_path: str = "storage/faiss/index.faiss",
        meta_path: str = "storage/faiss/chunks.json",
    ):
        self.index_path = Path(index_path)
        self.meta_path = Path(meta_path)

        if not self.meta_path.exists():
            raise FileNotFoundError(f"Metadata not found: {self.meta_path}")

        self.chunks = json.loads(self.meta_path.read_text(encoding="utf-8"))

    def _score(self, query: str, text: str) -> float:
        keywords = [
            "退货", "换货", "退款", "售后", "七天无理由", "签收",
            "质量问题", "破损", "运费", "物流", "发货", "丢件",
            "发票", "商品", "库存", "规格", "地址"
        ]

        score = 0.0

        for kw in keywords:
            if kw in query and kw in text:
                score += 2.0
            elif kw in text:
                score += 0.2

        # 简单字符重叠，防止完全没有关键词时无结果
        query_chars = set(query)
        text_chars = set(text)
        overlap = len(query_chars & text_chars)

        score += overlap * 0.01

        return score

    def search(self, query: str, top_k: int = 3, recall_k: int = 10) -> List[Dict[str, Any]]:
        scored = []

        for item in self.chunks:
            score = self._score(query, item["text"])

            scored.append({
                "id": item["id"],
                "source": item["source"],
                "chunk_id": item["chunk_id"],
                "text": item["text"],
                "retrieval_score": float(score),
                "rerank_score": float(score),
            })

        scored.sort(key=lambda x: x["rerank_score"], reverse=True)

        return scored[:min(top_k, len(scored))]


rag_engine = None


def get_rag_engine():
    global rag_engine

    if rag_engine is None:
        rag_engine = EcommerceRAG(
            index_path=os.getenv("FAISS_INDEX_PATH", "storage/faiss/index.faiss"),
            meta_path=os.getenv("FAISS_META_PATH", "storage/faiss/chunks.json"),
        )

    return rag_engine
