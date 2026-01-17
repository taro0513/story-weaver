"""
Storyline CRUD Operations
"""
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from story_manager_db import StoryManagerDB, WorldState, TimelineEvent


# Initialize story manager
manager = StoryManagerDB()


def get_world_state():
    """獲取世界狀態"""
    return manager.get_world_state()


def set_world_state(world_state: WorldState):
    """設置世界狀態"""
    manager.set_world_state(world_state)


def get_timeline() -> List[TimelineEvent]:
    """獲取時間線"""
    return manager.get_timeline()


def add_event(event: TimelineEvent):
    """添加事件"""
    manager.add_event(event)


def delete_event(event_id: str):
    """刪除事件"""
    manager.delete_event(event_id)


def update_event(event_id: str, updates: Dict[str, Any]):
    """更新事件"""
    manager.update_event(event_id, updates)


def get_event(event_id: str) -> Optional[TimelineEvent]:
    """獲取事件"""
    return manager.get_event(event_id)


def get_immutable_facts() -> List[str]:
    """獲取不可變事實"""
    return manager.get_immutable_facts()


def get_generation_prompt(request: str) -> str:
    """生成提示詞"""
    return manager.get_generation_prompt(request)


def get_suggestion_prompt(request: str) -> str:
    """獲取建議提示詞"""
    return manager.get_suggestion_prompt(request)


def validate_plot_prompt(request: str) -> str:
    """驗證劇情提示詞"""
    return manager.validate_plot_prompt(request)


def get_stats() -> Dict[str, Any]:
    """獲取統計信息"""
    return manager.get_stats()


def get_storylines() -> List[Dict[str, Any]]:
    """獲取故事線"""
    return manager.get_storylines()


def get_connections() -> List[Dict[str, Any]]:
    """獲取連接"""
    return manager.get_connections()


def get_timeline_map() -> Dict[str, Any]:
    """獲取時間線地圖"""
    return manager.get_timeline_map()


def update_timeline_map(data: Dict[str, Any]):
    """更新時間線地圖"""
    manager.update_timeline_map(data)


def create_event_connection(from_event: str, to_event: str, connection_type: str):
    """創建事件連接"""
    manager.create_event_connection(from_event, to_event, connection_type)


def delete_event_connection(from_event: str, to_event: str):
    """刪除事件連接"""
    manager.delete_event_connection(from_event, to_event)
