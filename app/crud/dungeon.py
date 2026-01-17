"""
CRUD operations for Dungeon system
"""
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app.models import Dungeon, Monster, NPC, Item, Element, Quest
from app.schemas.dungeon import (
    DungeonCreate,
    DungeonUpdate,
    MonsterCreate,
    MonsterUpdate,
    NPCCreate,
    NPCUpdate,
    ItemCreate,
    ItemUpdate,
    ElementCreate,
    ElementUpdate,
    QuestCreate,
    QuestUpdate
)


# ============ Dungeon CRUD ============
def get_dungeon(db: Session, dungeon_id: str) -> Optional[Dungeon]:
    """Get dungeon by ID with all related content"""
    return (
        db.query(Dungeon)
        .options(
            joinedload(Dungeon.monsters),
            joinedload(Dungeon.npcs),
            joinedload(Dungeon.items),
            joinedload(Dungeon.quests)
        )
        .filter(Dungeon.id == dungeon_id)
        .first()
    )


def get_dungeons(db: Session, skip: int = 0, limit: int = 100) -> List[Dungeon]:
    """Get list of dungeons"""
    return db.query(Dungeon).offset(skip).limit(limit).all()


def create_dungeon(db: Session, dungeon: DungeonCreate) -> Dungeon:
    """Create new dungeon"""
    db_dungeon = Dungeon(**dungeon.model_dump())
    db.add(db_dungeon)
    db.commit()
    db.refresh(db_dungeon)
    return db_dungeon


def update_dungeon(db: Session, dungeon_id: str, dungeon: DungeonUpdate) -> Optional[Dungeon]:
    """Update dungeon"""
    db_dungeon = get_dungeon(db, dungeon_id)
    if not db_dungeon:
        return None
    
    update_data = dungeon.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_dungeon, field, value)
    
    db.commit()
    db.refresh(db_dungeon)
    return db_dungeon


def delete_dungeon(db: Session, dungeon_id: str) -> bool:
    """Delete dungeon"""
    db_dungeon = get_dungeon(db, dungeon_id)
    if not db_dungeon:
        return False
    
    db.delete(db_dungeon)
    db.commit()
    return True


# ============ Monster CRUD ============
def get_monster(db: Session, monster_id: str) -> Optional[Monster]:
    """Get monster by ID"""
    return db.query(Monster).filter(Monster.id == monster_id).first()


def get_dungeon_monsters(db: Session, dungeon_id: str) -> List[Monster]:
    """Get all monsters in a dungeon"""
    return db.query(Monster).filter(Monster.dungeon_id == dungeon_id).all()


def create_monster(db: Session, monster: MonsterCreate) -> Monster:
    """Create new monster"""
    db_monster = Monster(**monster.model_dump())
    db.add(db_monster)
    db.commit()
    db.refresh(db_monster)
    return db_monster


def update_monster(db: Session, monster_id: str, monster: MonsterUpdate) -> Optional[Monster]:
    """Update monster"""
    db_monster = get_monster(db, monster_id)
    if not db_monster:
        return None
    
    update_data = monster.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_monster, field, value)
    
    db.commit()
    db.refresh(db_monster)
    return db_monster


def delete_monster(db: Session, monster_id: str) -> bool:
    """Delete monster"""
    db_monster = get_monster(db, monster_id)
    if not db_monster:
        return False
    
    db.delete(db_monster)
    db.commit()
    return True


# ============ NPC CRUD ============
def get_npc(db: Session, npc_id: str) -> Optional[NPC]:
    """Get NPC by ID"""
    return db.query(NPC).filter(NPC.id == npc_id).first()


def get_dungeon_npcs(db: Session, dungeon_id: str) -> List[NPC]:
    """Get all NPCs in a dungeon"""
    return db.query(NPC).filter(NPC.dungeon_id == dungeon_id).all()


def create_npc(db: Session, npc: NPCCreate) -> NPC:
    """Create new NPC"""
    db_npc = NPC(**npc.model_dump())
    db.add(db_npc)
    db.commit()
    db.refresh(db_npc)
    return db_npc


def update_npc(db: Session, npc_id: str, npc: NPCUpdate) -> Optional[NPC]:
    """Update NPC"""
    db_npc = get_npc(db, npc_id)
    if not db_npc:
        return None
    
    update_data = npc.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_npc, field, value)
    
    db.commit()
    db.refresh(db_npc)
    return db_npc


def delete_npc(db: Session, npc_id: str) -> bool:
    """Delete NPC"""
    db_npc = get_npc(db, npc_id)
    if not db_npc:
        return False
    
    db.delete(db_npc)
    db.commit()
    return True


# ============ Item CRUD ============
def get_item(db: Session, item_id: str) -> Optional[Item]:
    """Get item by ID"""
    return db.query(Item).filter(Item.id == item_id).first()


def get_dungeon_items(db: Session, dungeon_id: str) -> List[Item]:
    """Get all items in a dungeon"""
    return db.query(Item).filter(Item.dungeon_id == dungeon_id).all()


def create_item(db: Session, item: ItemCreate) -> Item:
    """Create new item"""
    db_item = Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def update_item(db: Session, item_id: str, item: ItemUpdate) -> Optional[Item]:
    """Update item"""
    db_item = get_item(db, item_id)
    if not db_item:
        return None
    
    update_data = item.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_item, field, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item


def delete_item(db: Session, item_id: str) -> bool:
    """Delete item"""
    db_item = get_item(db, item_id)
    if not db_item:
        return False
    
    db.delete(db_item)
    db.commit()
    return True


# ============ Element CRUD ============
def get_element(db: Session, element_id: str) -> Optional[Element]:
    """Get element by ID"""
    return db.query(Element).filter(Element.id == element_id).first()


def get_elements(db: Session) -> List[Element]:
    """Get all elements"""
    return db.query(Element).all()


def create_element(db: Session, element: ElementCreate) -> Element:
    """Create new element"""
    db_element = Element(**element.model_dump())
    db.add(db_element)
    db.commit()
    db.refresh(db_element)
    return db_element


def update_element(db: Session, element_id: str, element: ElementUpdate) -> Optional[Element]:
    """Update element"""
    db_element = get_element(db, element_id)
    if not db_element:
        return None
    
    update_data = element.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_element, field, value)
    
    db.commit()
    db.refresh(db_element)
    return db_element


def delete_element(db: Session, element_id: str) -> bool:
    """Delete element"""
    db_element = get_element(db, element_id)
    if not db_element:
        return False
    
    db.delete(db_element)
    db.commit()
    return True


# ============ Quest CRUD ============
def get_quest(db: Session, quest_id: str) -> Optional[Quest]:
    """Get quest by ID"""
    return db.query(Quest).filter(Quest.id == quest_id).first()


def get_quests(db: Session, dungeon_id: Optional[str] = None, skip: int = 0, limit: int = 100) -> List[Quest]:
    """Get list of quests"""
    query = db.query(Quest)
    if dungeon_id:
        query = query.filter(Quest.dungeon_id == dungeon_id)
    return query.offset(skip).limit(limit).all()


def create_quest(db: Session, quest: QuestCreate) -> Quest:
    """Create new quest"""
    import uuid
    quest_data = quest.model_dump()
    if not quest_data.get('id'):
        quest_data['id'] = str(uuid.uuid4())
    
    db_quest = Quest(**quest_data)
    db.add(db_quest)
    db.commit()
    db.refresh(db_quest)
    return db_quest


def update_quest(db: Session, quest_id: str, quest: QuestUpdate) -> Optional[Quest]:
    """Update quest"""
    db_quest = get_quest(db, quest_id)
    if not db_quest:
        return None
    
    update_data = quest.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_quest, field, value)
    
    db.commit()
    db.refresh(db_quest)
    return db_quest


def delete_quest(db: Session, quest_id: str) -> bool:
    """Delete quest"""
    db_quest = get_quest(db, quest_id)
    if not db_quest:
        return False
    
    db.delete(db_quest)
    db.commit()
    return True
