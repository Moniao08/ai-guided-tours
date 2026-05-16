import os
# 【关键】必须在导入 sentence_transformers 之前设置镜像源
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'

import json
import chromadb
from sentence_transformers import SentenceTransformer
from typing import List, Dict

class KnowledgeBaseRetriever:
    def __init__(self, db_path: str = "./chroma_db", model_name: str = "paraphrase-multilingual-MiniLM-L12-v2"):
        """
        初始化知识库检索器
        :param db_path: ChromaDB 持久化路径
        :param model_name: Sentence Transformers 模型名称
        """
        # 1. 初始化向量模型
        print(f"Loading embedding model: {model_name}...")
        try:
            self.model = SentenceTransformer(model_name)
        except Exception as e:
            print(f"模型加载失败，请检查网络或镜像源设置。错误信息: {e}")
            raise e
        
        # 2. 初始化 ChromaDB 客户端 (持久化模式)
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection_name = "scenic_knowledge"
        self.collection = None
        
    def _get_or_create_collection(self):
        """获取或创建 ChromaDB 集合"""
        if self.collection is None:
            try:
                self.collection = self.client.get_collection(name=self.collection_name)
                print(f"Loaded existing collection: {self.collection_name}")
            except Exception:
                self.collection = self.client.create_collection(name=self.collection_name)
                print(f"Created new collection: {self.collection_name}")
                
    def load_data_from_json(self, json_file_path: str):
        """
        从 JSON 文件加载数据并建立索引
        """
        self._get_or_create_collection()
        
        # 检查文件是否存在
        if not os.path.exists(json_file_path):
            raise FileNotFoundError(f"JSON file not found: {json_file_path}")

        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        documents = []
        metadatas = []
        ids = []
        
        # 处理 QA 对
        qa_pairs = data.get("qa_pairs_sample", [])
        for item in qa_pairs:
            # 构建用于嵌入的文本：结合问题、变体和答案，提高匹配率
            text_to_embed = f"{item['question']} {' '.join(item.get('question_variants', []))} {item['answer']}"
            documents.append(text_to_embed)
            metadatas.append({
                "type": "qa",
                "category": item.get("category", ""),
                "original_question": item["question"],
                "answer": item["answer"],
                "id": item["id"]
            })
            ids.append(item["id"])
            
        # 处理知识条目
        knowledge_items = data.get("knowledge_items_sample", [])
        for item in knowledge_items:
            text_to_embed = f"{item['title']} {item['content']}"
            documents.append(text_to_embed)
            metadatas.append({
                "type": "knowledge",
                "category": item.get("category", ""),
                "title": item["title"],
                "content": item["content"],
                "id": item["id"]
            })
            ids.append(item["id"])
            
        if not documents:
            print("No data found in JSON file.")
            return
            
        # 分批插入以避免内存溢出 (ChromaDB 建议批量操作)
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            end_idx = min(i + batch_size, len(documents))
            batch_docs = documents[i:end_idx]
            batch_metas = metadatas[i:end_idx]
            batch_ids = ids[i:end_idx]
            
            # 生成向量
            embeddings = self.model.encode(batch_docs).tolist()
            
            # 添加到 ChromaDB
            self.collection.add(
                embeddings=embeddings,
                documents=batch_docs,
                metadatas=batch_metas,
                ids=batch_ids
            )
            print(f"Indexed {end_idx}/{len(documents)} items...")
            
        print("Knowledge base indexing completed.")

    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        检索相关知识
        :param query: 用户查询
        :param top_k: 返回结果数量
        :return: 包含答案和元数据的列表
        """
        self._get_or_create_collection()
        
        # 1. 将查询转换为向量
        query_embedding = self.model.encode([query]).tolist()
        
        # 2. 在 ChromaDB 中搜索
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )
        
        formatted_results = []
        if results['ids'] and results['ids'][0]:
            for i, doc_id in enumerate(results['ids'][0]):
                metadata = results['metadatas'][0][i]
                distance = results['distances'][0][i] if 'distances' in results else None
                
                # 根据类型提取展示内容
                content = ""
                if metadata['type'] == 'qa':
                    content = metadata['answer']
                elif metadata['type'] == 'knowledge':
                    content = f"标题: {metadata['title']}\n内容: {metadata['content']}"
                    
                formatted_results.append({
                    "id": doc_id,
                    "content": content,
                    "category": metadata.get("category", ""),
                    "distance": distance,
                    "type": metadata['type']
                })
                
        return formatted_results

# --- 使用示例 ---
if __name__ == "__main__":
    # 1. 初始化检索器
    retriever = KnowledgeBaseRetriever(db_path="./chroma_db_scenic")
    
    # 2. 建立索引 (只需运行一次，后续可注释掉)
    # 【修复点】使用 r"" 原始字符串，或者将 \ 改为 /
    # 方式一：推荐，使用正斜杠
    json_path = "E:/AItest/backend/sdb.json" 
    
    # 方式二：使用原始字符串
    # json_path = r"E:\AItest\backend\sdb.json"
    
    # 方式三：动态获取当前脚本所在目录下的文件（更稳健，推荐用于项目部署）
    # import os
    # current_dir = os.path.dirname(os.path.abspath(__file__))
    # json_path = os.path.join(current_dir, "..", "sdb.json") # 假设 sdb.json 在 backend 目录下

    if os.path.exists(json_path):
        print(f"Found JSON file at: {json_path}")
        retriever.load_data_from_json(json_path)
        
        # 3. 测试检索
        query = "故宫几点开门？"
        print(f"\n用户提问: {query}")
        results = retriever.search(query, top_k=2)
        
        for res in results:
            print("-" * 20)
            print(f"类型: {res['type']}")
            print(f"分类: {res['category']}")
            print(f"相似度距离: {res['distance']:.4f}")
            print(f"回答:\n{res['content']}")
    else:
        print(f"Error: {json_path} not found.")
        print("Please check the file path and ensure the file exists.")