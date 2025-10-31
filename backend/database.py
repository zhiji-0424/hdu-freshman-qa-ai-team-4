import json
import os

_data = {}
filename = "data.json"

# 每次访问读取一次文件

def save(key, value):
    """保存数据到JSON文件"""
    try:
        _data[key] = value
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(_data, f, ensure_ascii=False, indent=4)
        # print(f"数据已保存到 {filename}")
    except Exception as e:
        # print(f"保存失败: {e}")
        pass

def read(key):
    """从JSON文件读取数据"""
    try:
        if not os.path.exists(filename):
            return {}
        
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f).get(key)
    except Exception as e:
        # print(f"读取失败: {e}")
        return {}

# import sqlite3
# import threading
# from typing import Optional, Any

# class ThreadSafeKVStore:
#     def __init__(self, db_path: str = ":memory:"):
#         """
#         初始化线程安全的键值存储
        
#         Args:
#             db_path: 数据库路径，默认为内存数据库
#         """
#         self.db_path = db_path
#         self._local = threading.local()
#         self._lock = threading.Lock()
#         self._initialize_database()
    
#     def _get_connection(self) -> sqlite3.Connection:
#         """获取线程专用的数据库连接"""
#         if not hasattr(self._local, 'connection'):
#             self._local.connection = sqlite3.connect(
#                 self.db_path, 
#                 check_same_thread=False,  # 允许不同线程使用同一连接
#                 timeout=30.0  # 设置超时时间
#             )
#             # 启用 WAL 模式提高并发性能
#             self._local.connection.execute("PRAGMA journal_mode=WAL")
#         return self._local.connection
    
#     def _initialize_database(self):
#         """初始化数据库表结构"""
#         with self._lock:  # 使用锁确保表只创建一次
#             conn = self._get_connection()
#             conn.execute('''
#                 CREATE TABLE IF NOT EXISTS key_value_store (
#                     key TEXT PRIMARY KEY,
#                     value BLOB,
#                     created_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                     updated_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#                 )
#             ''')
#             # 创建更新时间触发器
#             conn.execute('''
#                 CREATE TRIGGER IF NOT EXISTS update_timestamp 
#                 AFTER UPDATE ON key_value_store
#                 FOR EACH ROW
#                 BEGIN
#                     UPDATE key_value_store SET updated_time = CURRENT_TIMESTAMP 
#                     WHERE key = NEW.key;
#                 END
#             ''')
#             conn.commit()
    
#     def save(self, key: str, value: Any) -> bool:
#         """
#         保存键值对（线程安全）
        
#         Args:
#             key: 键
#             value: 值（支持任何可序列化的Python对象）
            
#         Returns:
#             bool: 操作是否成功
#         """
#         try:
#             conn = self._get_connection()
#             # 使用 INSERT OR REPLACE 实现 upsert 操作
#             conn.execute(
#                 "INSERT OR REPLACE INTO key_value_store (key, value) VALUES (?, ?)",
#                 (key, value)
#             )
#             conn.commit()
#             return True
#         except sqlite3.Error as e:
#             print(f"保存数据时出错: {e}")
#             conn.rollback()
#             return False
    
#     def read(self, key: str) -> Optional[Any]:
#         """
#         读取指定键的值（线程安全）
        
#         Args:
#             key: 要读取的键
            
#         Returns:
#             键对应的值，如果键不存在则返回 None
#         """
#         try:
#             conn = self._get_connection()
#             cursor = conn.execute(
#                 "SELECT value FROM key_value_store WHERE key = ?",
#                 (key,)
#             )
#             result = cursor.fetchone()
#             return result[0] if result else None
#         except sqlite3.Error as e:
#             print(f"读取数据时出错: {e}")
#             return None
    
#     def delete(self, key: str) -> bool:
#         """
#         删除指定键（线程安全）
        
#         Args:
#             key: 要删除的键
            
#         Returns:
#             bool: 操作是否成功
#         """
#         try:
#             conn = self._get_connection()
#             conn.execute("DELETE FROM key_value_store WHERE key = ?", (key,))
#             conn.commit()
#             return True
#         except sqlite3.Error as e:
#             print(f"删除数据时出错: {e}")
#             conn.rollback()
#             return False
    
#     def exists(self, key: str) -> bool:
#         """
#         检查键是否存在（线程安全）
        
#         Args:
#             key: 要检查的键
            
#         Returns:
#             bool: 键是否存在
#         """
#         try:
#             conn = self._get_connection()
#             cursor = conn.execute(
#                 "SELECT 1 FROM key_value_store WHERE key = ?",
#                 (key,)
#             )
#             return cursor.fetchone() is not None
#         except sqlite3.Error as e:
#             print(f"检查键存在性时出错: {e}")
#             return False
    
#     def close(self):
#         """关闭数据库连接"""
#         if hasattr(self._local, 'connection'):
#             self._local.connection.close()
#             del self._local.connection
    
#     def __enter__(self):
#         return self
    
#     def __exit__(self, exc_type, exc_val, exc_tb):
#         self.close()


# # 全局实例（可选）
# _kv_store = ThreadSafeKVStore("my_database.db")

# # 接口函数
# def save(key: str, value: Any) -> bool:
#     """保存键值对"""
#     return _kv_store.save(key, value)

# def read(key: str) -> Optional[Any]:
#     """读取键对应的值"""
#     return _kv_store.read(key)

# # 使用示例
# if __name__ == "__main__":
#     # 基本使用
#     save("name", "Alice")
#     save("age", 25)
    
#     print(read("name"))  # 输出: Alice
#     print(read("age"))   # 输出: 25
#     print(read("nonexistent"))  # 输出: None
    
#     # 多线程测试
#     def worker(thread_id):
#         for i in range(10):
#             key = f"thread_{thread_id}_key_{i}"
#             value = f"value_{i}"
#             save(key, value)
#             assert read(key) == value
    
#     threads = []
#     for i in range(5):
#         t = threading.Thread(target=worker, args=(i,))
#         threads.append(t)
#         t.start()
    
#     for t in threads:
#         t.join()
    
#     print("多线程测试完成！")