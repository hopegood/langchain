from langchain_core.embeddings import Embeddings
from sentence_transformers import SentenceTransformer  # 新增本地模型依赖
from typing import List
# ----------- 1. 自定义本地Embeddings -----------
class LocalEmbeddings(Embeddings):
    def __init__(self, model_path="BAAI/bge-small-zh"):
        # 加载本地模型（自动缓存，第二次无需下载）
        self.model = SentenceTransformer(model_path)
        
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        # 批量生成向量（比逐条处理快10倍）
        return self.model.encode(texts, normalize_embeddings=True).tolist()
    
    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text])[0]

# 创建嵌入模型
embeddings = LocalEmbeddings(model_path="D://工作文件夹//study//python//model//bge-small-zh")  # 指向你的本地模型路径