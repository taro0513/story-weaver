"""
數據庫連接和 ORM 模型
使用 SQLAlchemy 2.0
"""

from sqlalchemy import create_engine, Column, String, Integer, Text, TIMESTAMP, ForeignKey, JSON, Index, text, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime
from typing import Optional
import os

# 數據庫連接配置
DATABASE_URL = os.getenv(
    'DATABASE_URL',
    'postgresql://storyweaver:storyweaver_password@localhost:5432/storyweaver'
)

# 創建引擎
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)

# 創建會話工廠
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 基類
Base = declarative_base()

# ORM 模型
class WorldState(Base):
    __tablename__ = "world_states"

    id = Column(Integer, primary_key=True, index=True)
    world_name = Column(String(255), nullable=False)
    current_era = Column(String(255), nullable=False)
    active_factions = Column(JSONB, default=[])
    key_characters = Column(JSONB, default={})
    important_locations = Column(JSONB, default={})
    ongoing_conflicts = Column(JSONB, default=[])
    established_rules = Column(JSONB, default=[])
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

class Storyline(Base):
    __tablename__ = "storylines"

    id = Column(String(100), primary_key=True)
    name = Column(String(255), nullable=False)
    color = Column(String(20), nullable=False)
    description = Column(Text)
    summary = Column(Text)  # 故事摘要，基于所有事件生成
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 關係
    events = relationship("TimelineEvent", back_populates="storyline")

class TimelineEvent(Base):
    __tablename__ = "timeline_events"

    event_id = Column(String(50), primary_key=True)
    storyline_id = Column(String(100), ForeignKey('storylines.id'))
    timestamp = Column(String(255), nullable=False)
    event_type = Column(String(100), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    characters_involved = Column(JSONB, default=[])
    locations = Column(JSONB, default=[])
    consequences = Column(JSONB, default=[])
    facts_established = Column(JSONB, default=[])
    tags = Column(JSONB, default=[])
    position = Column(JSONB, default={"x": 100, "y": 100})
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 關係
    storyline = relationship("Storyline", back_populates="events")
    outgoing_connections = relationship(
        "EventConnection",
        foreign_keys="EventConnection.from_event_id",
        back_populates="from_event"
    )
    incoming_connections = relationship(
        "EventConnection",
        foreign_keys="EventConnection.to_event_id",
        back_populates="to_event"
    )

    # 索引
    __table_args__ = (
        Index('idx_events_storyline', 'storyline_id'),
        Index('idx_events_type', 'event_type'),
        Index('idx_events_tags', 'tags', postgresql_using='gin'),
    )

class EventConnection(Base):
    __tablename__ = "event_connections"

    id = Column(Integer, primary_key=True, index=True)
    from_event_id = Column(String(50), ForeignKey('timeline_events.event_id', ondelete='CASCADE'))
    to_event_id = Column(String(50), ForeignKey('timeline_events.event_id', ondelete='CASCADE'))
    connection_type = Column(String(50), default='leads_to')
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # 關係
    from_event = relationship(
        "TimelineEvent",
        foreign_keys=[from_event_id],
        back_populates="outgoing_connections"
    )
    to_event = relationship(
        "TimelineEvent",
        foreign_keys=[to_event_id],
        back_populates="incoming_connections"
    )

class ImmutableFact(Base):
    __tablename__ = "immutable_facts"

    id = Column(Integer, primary_key=True, index=True)
    fact = Column(Text, nullable=False)
    source_event_id = Column(String(50), ForeignKey('timeline_events.event_id', ondelete='SET NULL'))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

# Minecraft 副本系統
class Dungeon(Base):
    __tablename__ = "dungeons"

    id = Column(String(100), primary_key=True)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    story = Column(Text)  # 副本背景故事
    difficulty = Column(String(50))  # 簡單/普通/困難/地獄
    recommended_level = Column(String(50))
    base_event_id = Column(String(50), ForeignKey('timeline_events.event_id', ondelete='SET NULL'))
    base_storyline_id = Column(String(100), ForeignKey('storylines.id', ondelete='SET NULL'))
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    updated_at = Column(TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 關係
    monsters = relationship("Monster", back_populates="dungeon", cascade="all, delete-orphan")
    npcs = relationship("NPC", back_populates="dungeon", cascade="all, delete-orphan")
    items = relationship("Item", back_populates="dungeon", cascade="all, delete-orphan")
    quests = relationship("Quest", back_populates="dungeon", cascade="all, delete-orphan")

class Monster(Base):
    __tablename__ = "monsters"

    id = Column(String(100), primary_key=True)
    dungeon_id = Column(String(100), ForeignKey('dungeons.id', ondelete='CASCADE'))
    element_id = Column(String(100), ForeignKey('elements.id', ondelete='SET NULL'), nullable=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)  # 小怪/菁英怪/Boss
    story = Column(Text)  # 怪物背景故事
    description = Column(Text)
    health = Column(Integer)
    attack = Column(Integer)
    defense = Column(Integer)
    abilities = Column(JSONB, default=[])  # 技能列表
    spawn_location = Column(String(255))
    spawn_conditions = Column(Text)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # 關係
    dungeon = relationship("Dungeon", back_populates="monsters")
    element = relationship("Element", back_populates="monsters")
    drops = relationship("ItemDrop", back_populates="monster", cascade="all, delete-orphan")

class NPC(Base):
    __tablename__ = "npcs"

    id = Column(String(100), primary_key=True)
    dungeon_id = Column(String(100), ForeignKey('dungeons.id', ondelete='CASCADE'))
    name = Column(String(255), nullable=False)
    role = Column(String(100))  # 商人/任務給予者/守衛等
    story = Column(Text)  # NPC 背景故事
    description = Column(Text)
    dialogue = Column(JSONB, default=[])  # 對話選項
    location = Column(String(255))
    trades = Column(JSONB, default=[])  # 交易物品列表
    quests = Column(JSONB, default=[])  # 提供的任務
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # 關係
    dungeon = relationship("Dungeon", back_populates="npcs")

class Item(Base):
    __tablename__ = "items"

    id = Column(String(100), primary_key=True)
    dungeon_id = Column(String(100), ForeignKey('dungeons.id', ondelete='CASCADE'))
    element_id = Column(String(100), ForeignKey('elements.id', ondelete='SET NULL'), nullable=True)
    name = Column(String(255), nullable=False)
    type = Column(String(50), nullable=False)  # 武器/防具/消耗品/材料/特殊
    rarity = Column(String(50))  # 普通/稀有/史詩/傳說
    story = Column(Text)  # 物品背景故事
    description = Column(Text)  # 物品說明
    lore = Column(Text)  # 物品傳說
    stats = Column(JSONB, default={})  # 屬性加成
    effects = Column(JSONB, default=[])  # 特殊效果
    acquisition_method = Column(String(100))  # 掉落/獎勵/交易/任務
    created_at = Column(TIMESTAMP, default=datetime.utcnow)

    # 關係
    dungeon = relationship("Dungeon", back_populates="items")
    element = relationship("Element", back_populates="items")
    drops = relationship("ItemDrop", back_populates="item", cascade="all, delete-orphan")

class ItemDrop(Base):
    __tablename__ = "item_drops"

    id = Column(Integer, primary_key=True, index=True)
    monster_id = Column(String(100), ForeignKey('monsters.id', ondelete='CASCADE'))
    item_id = Column(String(100), ForeignKey('items.id', ondelete='CASCADE'))
    drop_rate = Column(Integer)  # 掉落率 0-100
    min_quantity = Column(Integer, default=1)
    max_quantity = Column(Integer, default=1)

    # 關係
    monster = relationship("Monster", back_populates="drops")
    item = relationship("Item", back_populates="drops")

class Element(Base):
    __tablename__ = "elements"
    
    id = Column(String(100), primary_key=True, index=True)
    name = Column(String(100), nullable=False)  # 火、水、地、風、光、暗
    type = Column(String(50))  # attack, defense, neutral
    color = Column(String(20))  # HEX color code
    icon = Column(String(100))  # emoji or icon name
    description = Column(Text)
    
    # 關係
    monsters = relationship("Monster", back_populates="element")
    items = relationship("Item", back_populates="element")
    quests = relationship("Quest", back_populates="element")

class Quest(Base):
    __tablename__ = "quests"
    
    id = Column(String(100), primary_key=True, index=True)
    dungeon_id = Column(String(100), ForeignKey('dungeons.id', ondelete='CASCADE'))
    element_id = Column(String(100), ForeignKey('elements.id', ondelete='SET NULL'), nullable=True)
    type = Column(String(20), nullable=False)  # daily, weekly
    title = Column(String(200), nullable=False)
    description = Column(Text)
    objectives = Column(JSONB)  # [{type: "kill", target: "monster_id", count: 10}, {type: "collect", item: "item_id", count: 5}]
    rewards = Column(JSONB)  # [{type: "item", item_id: "xxx", quantity: 1}, {type: "exp", amount: 100}]
    cooldown_hours = Column(Integer, default=24)  # 24 for daily, 168 for weekly
    is_active = Column(Boolean, default=True)
    reset_time = Column(TIMESTAMP, nullable=True)
    created_at = Column(TIMESTAMP, default=datetime.utcnow)
    
    # 關係
    dungeon = relationship("Dungeon", back_populates="quests")
    element = relationship("Element", back_populates="quests")

# 數據庫會話管理
def get_db():
    """獲取數據庫會話"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """初始化數據庫（創建所有表）"""
    Base.metadata.create_all(bind=engine)
    print("✓ 數據庫表已創建")

def test_connection():
    """測試數據庫連接"""
    try:
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        print("✓ 數據庫連接成功")
        return True
    except Exception as e:
        print(f"✗ 數據庫連接失敗: {e}")
        return False

if __name__ == "__main__":
    print("測試數據庫連接...")
    test_connection()
