"""
Pydantic schemas for Dungeon system
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ============ Element Schemas ============
class ElementBase(BaseModel):
    name: str = Field(..., description="Element name")
    type: Optional[str] = Field(None, description="Element type: attack, defense, neutral")
    color: Optional[str] = Field(None, description="HEX color code")
    icon: Optional[str] = Field(None, description="Emoji or icon name")
    description: Optional[str] = None


class ElementCreate(ElementBase):
    id: str = Field(..., description="Unique element ID")


class ElementUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None


class ElementResponse(ElementBase):
    id: str
    
    class Config:
        from_attributes = True


# ============ Monster Schemas ============
class MonsterBase(BaseModel):
    name: str
    type: str = Field(..., description="小怪/菁英怪/Boss")
    story: Optional[str] = None
    description: Optional[str] = None
    health: Optional[int] = None
    attack: Optional[int] = None
    defense: Optional[int] = None
    abilities: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    spawn_location: Optional[str] = None
    spawn_conditions: Optional[str] = None
    element_id: Optional[str] = None


class MonsterCreate(MonsterBase):
    id: str
    dungeon_id: str


class MonsterUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    story: Optional[str] = None
    description: Optional[str] = None
    health: Optional[int] = None
    attack: Optional[int] = None
    defense: Optional[int] = None
    abilities: Optional[List[Dict[str, Any]]] = None
    spawn_location: Optional[str] = None
    spawn_conditions: Optional[str] = None
    element_id: Optional[str] = None


class MonsterResponse(MonsterBase):
    id: str
    dungeon_id: str
    
    class Config:
        from_attributes = True


# ============ NPC Schemas ============
class NPCBase(BaseModel):
    name: str
    role: Optional[str] = None
    story: Optional[str] = None
    description: Optional[str] = None
    dialogue: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    location: Optional[str] = None
    trades: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    quests: Optional[List[Dict[str, Any]]] = Field(default_factory=list)


class NPCCreate(NPCBase):
    id: str
    dungeon_id: str


class NPCUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    story: Optional[str] = None
    description: Optional[str] = None
    dialogue: Optional[List[Dict[str, Any]]] = None
    location: Optional[str] = None
    trades: Optional[List[Dict[str, Any]]] = None
    quests: Optional[List[Dict[str, Any]]] = None


class NPCResponse(NPCBase):
    id: str
    dungeon_id: str
    
    class Config:
        from_attributes = True


# ============ Item Schemas ============
class ItemBase(BaseModel):
    name: str
    type: str = Field(..., description="武器/防具/消耗品/材料/特殊")
    rarity: Optional[str] = Field(None, description="普通/稀有/史詩/傳說")
    story: Optional[str] = None
    description: Optional[str] = None
    lore: Optional[str] = None
    stats: Optional[Dict[str, Any]] = Field(default_factory=dict)
    effects: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    acquisition_method: Optional[str] = None
    element_id: Optional[str] = None


class ItemCreate(ItemBase):
    id: str
    dungeon_id: str


class ItemUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    rarity: Optional[str] = None
    story: Optional[str] = None
    description: Optional[str] = None
    lore: Optional[str] = None
    stats: Optional[Dict[str, Any]] = None
    effects: Optional[List[Dict[str, Any]]] = None
    acquisition_method: Optional[str] = None
    element_id: Optional[str] = None


class ItemResponse(ItemBase):
    id: str
    dungeon_id: str
    
    class Config:
        from_attributes = True


# ============ Quest Schemas ============
class QuestBase(BaseModel):
    title: str
    description: Optional[str] = None
    type: Optional[str] = Field("daily", description="daily/weekly")
    objectives: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    rewards: Optional[List[Dict[str, Any]]] = Field(default_factory=list)
    cooldown_hours: Optional[int] = Field(24, description="冷卻時間（小時）")
    is_active: Optional[bool] = True
    element_id: Optional[str] = None


class QuestCreate(QuestBase):
    id: Optional[str] = None
    dungeon_id: str


class QuestUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[str] = None
    objectives: Optional[List[Dict[str, Any]]] = None
    rewards: Optional[List[Dict[str, Any]]] = None
    cooldown_hours: Optional[int] = None
    is_active: Optional[bool] = None
    element_id: Optional[str] = None


class QuestResponse(QuestBase):
    id: str
    dungeon_id: str
    
    class Config:
        from_attributes = True


# ============ Dungeon Schemas ============
class DungeonBase(BaseModel):
    name: str
    description: Optional[str] = None
    story: Optional[str] = None
    difficulty: Optional[str] = Field("普通", description="簡單/普通/困難/地獄")
    recommended_level: Optional[str] = None
    base_event_id: Optional[str] = None
    base_storyline_id: Optional[str] = None


class DungeonCreate(DungeonBase):
    id: str


class DungeonUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    story: Optional[str] = None
    difficulty: Optional[str] = None
    recommended_level: Optional[str] = None
    base_event_id: Optional[str] = None
    base_storyline_id: Optional[str] = None


class DungeonResponse(DungeonBase):
    id: str
    created_at: Optional[datetime] = None
    monsters: List[MonsterResponse] = Field(default_factory=list)
    npcs: List[NPCResponse] = Field(default_factory=list)
    items: List[ItemResponse] = Field(default_factory=list)
    quests: List[QuestResponse] = Field(default_factory=list)
    
    class Config:
        from_attributes = True


class DungeonListResponse(DungeonBase):
    id: str
    created_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ============ AI Generation ============
class GenerateContentRequest(BaseModel):
    api_key: str = Field(..., description="Claude API key")


class GenerateMonstersRequest(BaseModel):
    api_key: str = Field(..., description="Claude API key")
    count: int = Field(default=10, description="Number of monsters to generate", ge=1, le=20)
    include_boss: bool = Field(default=True, description="Include boss monster")


class GenerateNPCsRequest(BaseModel):
    api_key: str = Field(..., description="Claude API key")
    count: int = Field(default=3, description="Number of NPCs to generate", ge=1, le=10)


class GenerateItemsRequest(BaseModel):
    api_key: str = Field(..., description="Claude API key")
    count: int = Field(default=15, description="Number of items to generate", ge=1, le=30)


class GenerateQuestsRequest(BaseModel):
    api_key: str = Field(..., description="Claude API key")
    count: int = Field(default=3, description="Number of quests to generate", ge=1, le=10)


class GenerateContentResponse(BaseModel):
    success: bool
    message: str
    stats: Dict[str, int]
    raw_file: Optional[str] = None
