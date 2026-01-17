"""
Story Manager with PostgreSQL Database Support
"""
from typing import List, Dict, Any, Optional
from enum import Enum
from database import (
    SessionLocal, WorldState as WorldStateDB,
    TimelineEvent as TimelineEventDB, EventConnection,
    ImmutableFact, Storyline
)


class EventType(Enum):
    """事件類型"""
    WORLD_CREATION = "世界創建"
    CHARACTER_INTRODUCTION = "角色登場"
    MAJOR_EVENT = "重大事件"
    BATTLE = "戰鬥"
    DISCOVERY = "發現"
    DECISION = "決策"
    CONSEQUENCE = "後果"


class WorldState:
    """世界狀態"""
    def __init__(self, world_name: str, current_era: str, active_factions: List[str],
                 key_characters: Dict[str, str], important_locations: Optional[Dict[str, str]] = None,
                 ongoing_conflicts: Optional[List[str]] = None, established_rules: Optional[List[str]] = None):
        self.world_name = world_name
        self.current_era = current_era
        self.active_factions = active_factions
        self.key_characters = key_characters
        self.important_locations = important_locations or {}
        self.ongoing_conflicts = ongoing_conflicts or []
        self.established_rules = established_rules or []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'world_name': self.world_name,
            'current_era': self.current_era,
            'active_factions': self.active_factions,
            'key_characters': self.key_characters,
            'important_locations': self.important_locations,
            'ongoing_conflicts': self.ongoing_conflicts,
            'established_rules': self.established_rules
        }


class TimelineEvent:
    """時間線事件"""
    def __init__(self, event_id: str, timestamp: str, event_type: str, title: str,
                 description: str, characters_involved: Optional[List[str]] = None,
                 locations: Optional[List[str]] = None, consequences: Optional[List[str]] = None,
                 facts_established: Optional[List[str]] = None, tags: Optional[List[str]] = None,
                 storyline_id: str = "main", position: Optional[Dict[str, float]] = None):
        self.event_id = event_id
        self.timestamp = timestamp
        self.event_type = event_type
        self.title = title
        self.description = description
        self.characters_involved = characters_involved or []
        self.locations = locations or []
        self.consequences = consequences or []
        self.facts_established = facts_established or []
        self.tags = tags or []
        self.storyline_id = storyline_id
        self.position = position or {'x': 0, 'y': 0}
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': self.event_id,
            'timestamp': self.timestamp,
            'event_type': self.event_type,
            'title': self.title,
            'description': self.description,
            'characters_involved': self.characters_involved,
            'locations': self.locations,
            'consequences': self.consequences,
            'facts_established': self.facts_established,
            'tags': self.tags,
            'storyline_id': self.storyline_id,
            'position': self.position
        }


class StoryManagerDB:
    """故事管理器 - PostgreSQL 版本"""
    
    def __init__(self):
        """初始化數據庫連接"""
        pass
    
    def get_world_state(self) -> Optional[WorldState]:
        """獲取世界狀態"""
        session = SessionLocal()
        try:
            ws = session.query(WorldStateDB).first()
            if ws:
                return WorldState(
                    world_name=ws.world_name,
                    current_era=ws.current_era,
                    active_factions=ws.active_factions,
                    key_characters=ws.key_characters,
                    important_locations=ws.important_locations,
                    ongoing_conflicts=ws.ongoing_conflicts,
                    established_rules=ws.established_rules
                )
            return None
        finally:
            session.close()
    
    def set_world_state(self, world_state: WorldState):
        """設定世界狀態"""
        session = SessionLocal()
        try:
            # 刪除舊的世界狀態
            session.query(WorldStateDB).delete()
            
            # 創建新的世界狀態
            ws = WorldStateDB(
                world_name=world_state.world_name,
                current_era=world_state.current_era,
                active_factions=world_state.active_factions,
                key_characters=world_state.key_characters,
                important_locations=world_state.important_locations,
                ongoing_conflicts=world_state.ongoing_conflicts,
                established_rules=world_state.established_rules
            )
            session.add(ws)
            session.commit()
        finally:
            session.close()
    
    def get_timeline(self) -> List[TimelineEvent]:
        """獲取時間線"""
        session = SessionLocal()
        try:
            events = session.query(TimelineEventDB).order_by(TimelineEventDB.timestamp).all()
            return [TimelineEvent(
                event_id=e.event_id,
                timestamp=e.timestamp,
                event_type=e.event_type,
                title=e.title,
                description=e.description,
                characters_involved=e.characters_involved or [],
                locations=e.locations or [],
                consequences=e.consequences or [],
                facts_established=e.facts_established or [],
                tags=e.tags or [],
                storyline_id=e.storyline_id,
                position=e.position or {'x': 0, 'y': 0}
            ) for e in events]
        finally:
            session.close()
    
    def add_event(self, event: TimelineEvent):
        """添加事件"""
        session = SessionLocal()
        try:
            e = TimelineEventDB(
                event_id=event.event_id,
                timestamp=event.timestamp,
                event_type=event.event_type,
                title=event.title,
                description=event.description,
                characters_involved=event.characters_involved,
                locations=event.locations,
                consequences=event.consequences,
                facts_established=event.facts_established,
                tags=event.tags,
                storyline_id=event.storyline_id,
                position=event.position
            )
            session.add(e)
            session.commit()
        finally:
            session.close()
    
    def delete_event(self, event_id: str):
        """刪除事件"""
        session = SessionLocal()
        try:
            session.query(TimelineEventDB).filter_by(event_id=event_id).delete()
            session.commit()
        finally:
            session.close()
    
    def update_event(self, event_id: str, updates: Dict[str, Any]):
        """更新事件"""
        session = SessionLocal()
        try:
            event = session.query(TimelineEventDB).filter_by(event_id=event_id).first()
            if event:
                for key, value in updates.items():
                    if hasattr(event, key):
                        setattr(event, key, value)
                session.commit()
        finally:
            session.close()
    
    def get_event(self, event_id: str) -> Optional[TimelineEvent]:
        """獲取單個事件"""
        session = SessionLocal()
        try:
            e = session.query(TimelineEventDB).filter_by(event_id=event_id).first()
            if e:
                return TimelineEvent(
                    event_id=e.event_id,
                    timestamp=e.timestamp,
                    event_type=e.event_type,
                    title=e.title,
                    description=e.description,
                    characters_involved=e.characters_involved or [],
                    locations=e.locations or [],
                    consequences=e.consequences or [],
                    facts_established=e.facts_established or [],
                    tags=e.tags or [],
                    storyline_id=e.storyline_id,
                    position=e.position or {'x': 0, 'y': 0}
                )
            return None
        finally:
            session.close()
    
    def get_immutable_facts(self) -> List[str]:
        """獲取不可變事實"""
        session = SessionLocal()
        try:
            facts = session.query(ImmutableFact).all()
            return [f.fact_text for f in facts]
        finally:
            session.close()
    
    def get_generation_prompt(self, request: str) -> str:
        """生成提示詞"""
        world_state = self.get_world_state()
        timeline = self.get_timeline()
        facts = self.get_immutable_facts()
        
        prompt = f"""# 世界觀設定

{world_state.to_dict() if world_state else '未初始化'}

# 已確立的事實

{chr(10).join(f'- {fact}' for fact in facts)}

# 時間線

{chr(10).join(f'{e.timestamp}: {e.title}' for e in timeline[-5:])}

# 用戶請求

{request}

請根據以上世界觀和已有情節,生成合適的內容。"""
        
        return prompt
    
    def get_suggestion_prompt(self, request: str) -> str:
        """獲取建議提示詞"""
        return self.get_generation_prompt(request)
    
    def validate_plot_prompt(self, request: str) -> str:
        """驗證劇情提示詞"""
        return self.get_generation_prompt(request)
    
    def get_stats(self) -> Dict[str, Any]:
        """獲取統計數據"""
        session = SessionLocal()
        try:
            return {
                'total_events': session.query(TimelineEventDB).count(),
                'total_facts': session.query(ImmutableFact).count()
            }
        finally:
            session.close()
    
    def get_storylines(self) -> List[Dict[str, Any]]:
        """獲取所有故事線"""
        session = SessionLocal()
        try:
            storylines = session.query(Storyline).all()
            return [{
                'id': s.id,
                'name': s.name,
                'description': s.description,
                'color': s.color
            } for s in storylines]
        finally:
            session.close()
    
    def get_connections(self) -> List[Dict[str, Any]]:
        """獲取事件連接"""
        session = SessionLocal()
        try:
            connections = session.query(EventConnection).all()
            return [{
                'from_event': c.from_event,
                'to_event': c.to_event,
                'connection_type': c.connection_type
            } for c in connections]
        finally:
            session.close()
    
    def get_timeline_map(self) -> Dict[str, Any]:
        """獲取時間線地圖"""
        return {
            'storylines': self.get_storylines(),
            'events': [e.to_dict() for e in self.get_timeline()],
            'connections': self.get_connections()
        }
    
    def update_timeline_map(self, data: Dict[str, Any]):
        """更新時間線地圖"""
        # 實現更新邏輯
        pass
    
    def get_event_connections(self) -> List[Dict[str, Any]]:
        """獲取事件連接"""
        return self.get_connections()
    
    def create_event_connection(self, from_event: str, to_event: str, connection_type: str):
        """創建事件連接"""
        session = SessionLocal()
        try:
            conn = EventConnection(
                from_event=from_event,
                to_event=to_event,
                connection_type=connection_type
            )
            session.add(conn)
            session.commit()
        finally:
            session.close()
    
    def delete_event_connection(self, from_event: str, to_event: str):
        """刪除事件連接"""
        session = SessionLocal()
        try:
            session.query(EventConnection).filter_by(
                from_event=from_event,
                to_event=to_event
            ).delete()
            session.commit()
        finally:
            session.close()
