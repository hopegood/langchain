from typing import Optional,Dict
import pandas as pd
class MetadataManager:
    """
    管理表单数据的元数据信息
    """
    
    def __init__(self, csv_file_path: Optional[str] = None):
        self.metadata_df = None
        if csv_file_path:
            self.load_metadata_from_csv(csv_file_path)
    
    def load_metadata_from_csv(self, csv_file_path: str):
        """从CSV文件加载元数据"""
        df = pd.read_csv(csv_file_path)
        # 提取唯一的字段组合
        self.metadata_df = df[['Label', 'jsonprop', 'jsonpointer']].drop_duplicates()
    
    def generate_metadata_context(self) -> str:
        """生成用于LLM提示的元数据上下文"""
        if self.metadata_df is None or self.metadata_df.empty:
            return "暂无可用的元数据信息。"
        
        context_lines = ["可用的表单字段信息如下："]
        
        for _, row in self.metadata_df.iterrows():
            context_lines.append(
                f"- 标签 '{row['Label']}': 对应的属性名为 '{row['jsonprop']}', "
                f"JSON指针为 '{row['jsonpointer']}'"
            )
        
        # 添加常见的查询模式说明
        context_lines.extend([
            "\n常见的查询操作说明：",
            "- '唯一的值' 对应数据库中的 DISTINCT 操作",
            "- '有多少个' 对应 COUNT 聚合操作", 
            "- '是否包含' 对应属性值筛选操作",
            "- '活跃的' 通常对应 status 字段的 'active' 值"
        ])
        
        return "\n".join(context_lines)
    
    def get_field_mapping(self) -> Dict[str, Dict[str, str]]:
        """获取字段映射关系"""
        if self.metadata_df is None:
            return {}
        
        mapping = {}
        for _, row in self.metadata_df.iterrows():
            mapping[row['Label'].lower()] = {
                'jsonprop': row['jsonprop'],
                'jsonpointer': row['jsonpointer']
            }
        return mapping

