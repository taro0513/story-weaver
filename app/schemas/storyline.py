"""
Storyline Pydantic Schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class WorldStateBase(BaseModel):
    """世界狀態基礎模型"""
    world_name: str
    current_era: str
    active_factions: List[str]
    key_characters: Dict[str, str]
    important_locations: Optional[Dict[str, str]] = None
    ongoing_conflicts: List[str]
    established_rules: Optional[List[str]] = None


class WorldStateResponse(WorldStateBase):
    """世界狀態響應"""
    pass


class TimelineEventBase(BaseModel):
    """時間線事件基礎模型"""
    event_id: str
    timestamp: str
    event_type: str
    title: str
    description: str
    characters_involved: Optional[List[str]] = None
    locations: Optional[List[str]] = None
    consequences: Optional[List[str]] = None
    facts_established: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    storyline_id: Optional[str] = "main"
    position: Optional[Dict[str, float]] = None


class TimelineEventCreate(TimelineEventBase):
    """創建時間線事件"""
    pass


class TimelineEventUpdate(BaseModel):
    """更新時間線事件"""
    timestamp: Optional[str] = None
    event_type: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    characters_involved: Optional[List[str]] = None
    locations: Optional[List[str]] = None
    consequences: Optional[List[str]] = None
    facts_established: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    storyline_id: Optional[str] = None
    position: Optional[Dict[str, float]] = None


class TimelineEventResponse(TimelineEventBase):
    """時間線事件響應"""
    pass


class GeneratePromptRequest(BaseModel):
    """生成提示詞請求"""
    request: str
    type: str = "generate"


class ClaudeRequest(BaseModel):
    """Claude API 請求"""
    api_key: str
    prompt: str


class TimelineMapModel(BaseModel):
    """時間線地圖模型"""
    storylines: List[Dict[str, Any]]
    events: List[Dict[str, Any]]
    connections: List[Dict[str, Any]]


class RegenerateStoryRequest(BaseModel):
    """重新生成故事請求"""
    api_key: str
    timeline_data: Dict[str, Any]


class StorylineSummaryRequest(BaseModel):
    """故事線摘要請求"""
    api_key: Optional[str] = None
    summary: Optional[str] = None


class StorylineSummaryResponse(BaseModel):
    """故事線摘要響應"""
    storyline_id: str
    name: str
    summary: str
