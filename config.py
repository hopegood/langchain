import os
# 配置
class Config:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.milvus_host = "192.168.3.12"
        self.milvus_port = os.getenv("MILVUS_PORT", "19530")
        self.collection_name = "form_data_collection"