import os
import json
from pathlib import Path

# 限制线程，降低 Mac 上 torch / tokenizer 崩溃概率
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import faiss
import numpy as np
import torch
import torch.nn.functional as F
from tqdm import tqdm
from transformers import AutoTokenizer, AutoModel


KB_DIR = Path("data/kb")
INDEX_PATH = Path("storage/faiss/index.faiss")
META_PATH = Path("storage/faiss/chunks.json")

# 先用 BGE-M3。若你的 Mac 仍然崩，把这里改成：
# MODEL_NAME = "BAAI/bge-small-zh-v1.5"
MODEL_NAME = "BAAI/bge-m3"


def read_markdown_files():
    docs = []
    for file in KB_DIR.glob("*.md"):
        text = file.read_text(encoding="utf-8")
        docs.append({"source": file.name, "text": text})
    return docs


def chunk_text(text, chunk_size=500, overlap=80):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk.strip())

        start += chunk_size - overlap

    return chunks


def mean_pooling(model_output, attention_mask):
    token_embeddings = model_output.last_hidden_state
    input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()

    summed = torch.sum(token_embeddings * input_mask_expanded, dim=1)
    counts = torch.clamp(input_mask_expanded.sum(dim=1), min=1e-9)

    return summed / counts


@torch.no_grad()
def encode_texts(texts, tokenizer, model, batch_size=2, max_length=512):
    all_embeddings = []

    model.eval()

    for i in tqdm(range(0, len(texts), batch_size), desc="Encoding"):
        batch = texts[i:i + batch_size]

        inputs = tokenizer(
            batch,
            padding=True,
            truncation=True,
            max_length=max_length,
            return_tensors="pt"
        )

        outputs = model(**inputs)
        embeddings = mean_pooling(outputs, inputs["attention_mask"])
        embeddings = F.normalize(embeddings, p=2, dim=1)

        all_embeddings.append(embeddings.cpu().numpy())

    return np.vstack(all_embeddings).astype("float32")


def main():
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)

    docs = read_markdown_files()

    if not docs:
        raise RuntimeError("data/kb 目录下没有 .md 知识库文件，请先创建售后政策.md、物流政策.md、商品说明.md")

    all_chunks = []

    for doc in docs:
        chunks = chunk_text(doc["text"])

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "id": len(all_chunks),
                "source": doc["source"],
                "chunk_id": i,
                "text": chunk
            })

    if not all_chunks:
        raise RuntimeError("知识库文件存在，但切分后没有有效文本，请检查 data/kb/*.md 内容")

    print(f"Loaded docs: {len(docs)}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Loading embedding model: {MODEL_NAME}")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)

    texts = [item["text"] for item in all_chunks]
    embeddings = encode_texts(
        texts=texts,
        tokenizer=tokenizer,
        model=model,
        batch_size=2,
        max_length=512
    )

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    META_PATH.write_text(
        json.dumps(all_chunks, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Saved FAISS index to {INDEX_PATH}")
    print(f"Saved metadata to {META_PATH}")
    print("Build FAISS success.")


if __name__ == "__main__":
    main()
