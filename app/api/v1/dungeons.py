"""
Dungeon API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.schemas.dungeon import (
    DungeonResponse,
    DungeonListResponse,
    DungeonCreate,
    DungeonUpdate,
    MonsterResponse,
    MonsterCreate,
    MonsterUpdate,
    NPCResponse,
    NPCCreate,
    NPCUpdate,
    ItemResponse,
    ItemCreate,
    ItemUpdate,
    ElementResponse,
    ElementCreate,
    ElementUpdate,
    QuestResponse,
    QuestCreate,
    QuestUpdate,
    GenerateContentRequest,
    GenerateContentResponse,
    GenerateMonstersRequest,
    GenerateNPCsRequest,
    GenerateItemsRequest,
    GenerateQuestsRequest
)
from app.crud import dungeon as crud
from app.crud import storyline as storyline_crud
from fastapi.responses import StreamingResponse
import anthropic
import json
import os
import re
import yaml
import zipfile
import io
from datetime import datetime

router = APIRouter()


# ============ Dungeon Endpoints ============
@router.get("/dungeons", response_model=List[DungeonListResponse])
def list_dungeons(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get list of all dungeons"""
    dungeons = crud.get_dungeons(db, skip=skip, limit=limit)
    if not dungeons:
        return []
    return dungeons


@router.get("/dungeons/{dungeon_id}", response_model=DungeonResponse)
def get_dungeon(dungeon_id: str, db: Session = Depends(get_db)):
    """Get dungeon by ID with all content"""
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    return dungeon


@router.post("/dungeons", response_model=DungeonResponse, status_code=status.HTTP_201_CREATED)
def create_dungeon(dungeon: DungeonCreate, db: Session = Depends(get_db)):
    """Create new dungeon"""
    return crud.create_dungeon(db, dungeon)


@router.put("/dungeons/{dungeon_id}", response_model=DungeonResponse)
def update_dungeon(
    dungeon_id: str,
    dungeon: DungeonUpdate,
    db: Session = Depends(get_db)
):
    """Update dungeon"""
    updated_dungeon = crud.update_dungeon(db, dungeon_id, dungeon)
    if not updated_dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    return updated_dungeon


@router.delete("/dungeons/{dungeon_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_dungeon(dungeon_id: str, db: Session = Depends(get_db)):
    """Delete dungeon"""
    success = crud.delete_dungeon(db, dungeon_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    return None


@router.get("/dungeons/{dungeon_id}/export-minecraft")
def export_dungeon_to_minecraft(dungeon_id: str, db: Session = Depends(get_db)):
    """Export dungeon to Minecraft config files (Hologram + MythicMobs)"""
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    
    # Create in-memory zip file
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # 1. Generate Hologram config
        hologram_config = {
            'location': 'world:0:100:0',  # Default location, user should modify
            'enabled': True,
            'display-range': 48,
            'update-range': 48,
            'update-interval': 20,
            'facing': 0.0,
            'down-origin': False,
            'pages': [{
                'lines': [
                    {'content': 'Blank Line', 'height': 0.3},
                    {'content': f'&6&l{dungeon.name}'},
                    {'content': 'Blank Line', 'height': 0.2},
                    {'content': f'&7{dungeon.description or "副本描述"}'},
                    {'content': 'Blank Line', 'height': 0.2},
                    {'content': f'&e難度: &c{dungeon.difficulty}'},
                    {'content': f'&e建議等級: &a{dungeon.recommended_level or "未設定"}'},
                ],
                'actions': {}
            }]
        }
        
        hologram_yaml = yaml.dump(hologram_config, allow_unicode=True, sort_keys=False)
        zip_file.writestr(f'holograms/{dungeon.id}.yml', hologram_yaml)
        
        # 2. Generate MythicMobs Items config
        if dungeon.items:
            items_config = {}
            for item in dungeon.items:
                item_id = item.id.replace('-', '_').replace(' ', '_')
                
                # Determine Minecraft material type
                material = 'DIAMOND_SWORD'
                if item.type:
                    if '劍' in item.type or 'sword' in item.type.lower():
                        material = 'DIAMOND_SWORD'
                    elif '弓' in item.type or 'bow' in item.type.lower():
                        material = 'BOW'
                    elif '頭盔' in item.type or 'helmet' in item.type.lower():
                        material = 'DIAMOND_HELMET'
                    elif '胸甲' in item.type or 'chestplate' in item.type.lower():
                        material = 'DIAMOND_CHESTPLATE'
                    elif '護腿' in item.type or 'leggings' in item.type.lower():
                        material = 'DIAMOND_LEGGINGS'
                    elif '靴子' in item.type or 'boots' in item.type.lower():
                        material = 'DIAMOND_BOOTS'
                    elif '藥水' in item.type or 'potion' in item.type.lower():
                        material = 'POTION'
                
                # Rarity color
                rarity_colors = {
                    '普通': '&f',
                    '稀有': '&9',
                    '史詩': '&5',
                    '傳說': '&6'
                }
                color = rarity_colors.get(item.rarity, '&f')
                
                item_config = {
                    'Id': material,
                    'Display': f'{color}{item.name}',
                    'Lore': [f'&7{item.description or ""}']
                }
                
                # Add attributes if available
                if item.stats:
                    attributes = {}
                    if 'attack' in str(item.stats).lower():
                        attributes['Damage'] = 10
                    if 'defense' in str(item.stats).lower():
                        attributes['Armor'] = 5
                    if attributes:
                        item_config['Attributes'] = {'MainHand': attributes}
                
                items_config[item_id] = item_config
            
            items_yaml = yaml.dump(items_config, allow_unicode=True, sort_keys=False)
            zip_file.writestr(f'MythicMobs/Items/{dungeon.id}_items.yml', items_yaml)
        
        # 3. Generate MythicMobs Monsters config
        if dungeon.monsters:
            mobs_config = {}
            for monster in dungeon.monsters:
                mob_id = monster.id.replace('-', '_').replace(' ', '_')
                
                # Determine mob type
                mob_type = 'ZOMBIE'
                if monster.type == 'Boss':
                    mob_type = 'WITHER_SKELETON'
                elif monster.type == '菁英怪':
                    mob_type = 'SKELETON'
                elif '史萊姆' in monster.name:
                    mob_type = 'SLIME'
                elif '蜘蛛' in monster.name:
                    mob_type = 'SPIDER'
                elif '骷髏' in monster.name:
                    mob_type = 'SKELETON'
                elif '殭屍' in monster.name:
                    mob_type = 'ZOMBIE'
                
                # Type color
                type_colors = {
                    'Boss': '&4&l',
                    '菁英怪': '&6',
                    '小怪': '&f'
                }
                color = type_colors.get(monster.type, '&f')
                
                mob_config = {
                    'Type': mob_type,
                    'Display': f'{color}{monster.name}',
                    'Health': monster.health or 100,
                    'Damage': monster.attack or 5,
                    'Options': {
                        'MovementSpeed': 0.2,
                        'PreventOtherDrops': True,
                        'MaxCombatDistance': 30
                    }
                }
                
                if monster.type == 'Boss':
                    mob_config['Options']['KnockbackResistance'] = 0.8
                
                # Add abilities as skills
                if monster.abilities:
                    skills = []
                    for idx, ability in enumerate(monster.abilities):
                        skill_name = ability.get('name', f'Skill{idx}')
                        skills.append(f"skill{{s={skill_name}}} 0.2")
                    if skills:
                        mob_config['Skills'] = skills
                
                mobs_config[mob_id] = mob_config
            
            mobs_yaml = yaml.dump(mobs_config, allow_unicode=True, sort_keys=False)
            zip_file.writestr(f'MythicMobs/Mobs/{dungeon.id}_mobs.yml', mobs_yaml)
        
        # 4. Generate README
        readme_content = f"""# {dungeon.name} - Minecraft 配置文件

## 說明
此壓縮包包含了副本 "{dungeon.name}" 的 Minecraft 配置文件。

## 文件結構
- `holograms/{dungeon.id}.yml` - DecentHolograms 全息圖配置
- `MythicMobs/Items/{dungeon.id}_items.yml` - MythicMobs 物品配置
- `MythicMobs/Mobs/{dungeon.id}_mobs.yml` - MythicMobs 怪物配置

## 安裝步驟
1. 將 `holograms/` 目錄中的文件複製到服務器的 `plugins/DecentHolograms/holograms/` 目錄
2. 將 `MythicMobs/Items/` 目錄中的文件複製到 `plugins/MythicMobs/Items/` 目錄
3. 將 `MythicMobs/Mobs/` 目錄中的文件複製到 `plugins/MythicMobs/Mobs/` 目錄
4. 在游戲中執行 `/holo reload` 和 `/mm reload` 重新加載配置

## 注意事項
- 全息圖的位置 (location) 需要手動調整為你服務器的實際坐標
- 物品和怪物的屬性可能需要根據你的服務器平衡進行調整
- 技能 (Skills) 需要在 MythicMobs 中單獨配置

## 副本信息
- 名稱: {dungeon.name}
- 描述: {dungeon.description or "無"}
- 難度: {dungeon.difficulty}
- 建議等級: {dungeon.recommended_level or "未設定"}
- 怪物數量: {len(dungeon.monsters) if dungeon.monsters else 0}
- 物品數量: {len(dungeon.items) if dungeon.items else 0}
- NPC數量: {len(dungeon.npcs) if dungeon.npcs else 0}
- 任務數量: {len(dungeon.quests) if dungeon.quests else 0}

生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        zip_file.writestr('README.md', readme_content)
    
    # Reset buffer position
    zip_buffer.seek(0)
    
    # Return as downloadable file
    return StreamingResponse(
        zip_buffer,
        media_type='application/zip',
        headers={
            'Content-Disposition': f'attachment; filename="{dungeon.id}_minecraft_config.zip"'
        }
    )
    success = crud.delete_dungeon(db, dungeon_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    return None


@router.post("/dungeons/{dungeon_id}/generate", response_model=GenerateContentResponse)
def generate_dungeon_content(
    dungeon_id: str,
    request: GenerateContentRequest,
    db: Session = Depends(get_db)
):
    """Generate dungeon content using AI"""
    from app.models import TimelineEvent
    
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    
    # Build context
    context = f"副本名稱：{dungeon.name}\n難度：{dungeon.difficulty}\n"
    if dungeon.description:
        context += f"描述：{dungeon.description}\n"
    
    if dungeon.base_event_id:
        event = db.query(TimelineEvent).filter_by(event_id=dungeon.base_event_id).first()
        if event:
            context += f"\n基準事件：\n標題：{event.title}\n描述：{event.description}\n"
    
    # Call Claude API
    client = anthropic.Anthropic(api_key=request.api_key)
    
    prompt = f"""你是一個專業的 Minecraft 副本設計師。請根據以下信息設計一個完整的副本內容。

{context}

請生成以下內容，以 JSON 格式返回。**重要：只返回純 JSON，不要任何其他文字、說明或 markdown 標記。**

返回格式：
{{
  "story": "副本的完整背景故事（200-300字）",
  "monsters": [
    {{
      "id": "唯一ID",
      "name": "怪物名稱",
      "type": "小怪/菁英怪/Boss",
      "story": "怪物背景故事（100-150字）",
      "description": "外觀和行為描述",
      "health": 血量數值,
      "attack": 攻擊力數值,
      "defense": 防禦力數值,
      "abilities": [{{"name": "技能名", "description": "技能描述", "cooldown": 冷卻秒數}}],
      "spawn_location": "生成位置",
      "spawn_conditions": "生成條件"
    }}
  ],
  "npcs": [
    {{
      "id": "唯一ID",
      "name": "NPC名稱",
      "role": "商人/守衛/任務給予者",
      "story": "NPC背景故事（100-150字）",
      "description": "外觀和性格描述",
      "dialogue": [{{"trigger": "觸發條件", "text": "對話內容"}}],
      "location": "所在位置",
      "trades": [{{"give": "玩家給予物品", "quantity_give": 數量, "receive": "NPC給予物品", "quantity_receive": 數量}}]
    }}
  ],
  "items": [
    {{
      "id": "唯一ID",
      "name": "物品名稱",
      "type": "武器/防具/消耗品/材料",
      "rarity": "普通/稀有/史詩/傳說",
      "story": "物品背景故事（80-120字）",
      "description": "物品效果說明",
      "lore": "物品傳說",
      "stats": {{"攻擊": 10, "防禦": 5}},
      "effects": [{{"name": "效果名", "description": "效果描述", "duration": 持續秒數}}],
      "acquisition_method": "Boss掉落/NPC交易/任務獎勵"
    }}
  ]
}}

要求：
- 生成 5-7 個小怪，2-3 個菁英怪，1 個 Boss
- 生成 2-3 個 NPC
- 生成 10-15 個物品
- 符合 Minecraft 風格
- 故事連貫
- **確保 JSON 格式完全正確，不要有 trailing commas**
- **只返回 JSON，不要 markdown 代碼塊標記**"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=8000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        raw_content = message.content[0].text.strip()
        
        # Save raw AI response to file
        import os
        from datetime import datetime
        os.makedirs("ai_responses", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_file_path = f"ai_responses/dungeon_{dungeon_id}_{timestamp}.txt"
        with open(raw_file_path, "w", encoding="utf-8") as f:
            f.write(raw_content)
        
        content = raw_content
        
        # Remove markdown code blocks if present
        if content.startswith('```json'):
            content = content[7:]  # Remove ```json
        elif content.startswith('```'):
            content = content[3:]  # Remove ```
        if content.endswith('```'):
            content = content[:-3]  # Remove trailing ```
        content = content.strip()
        
        # Extract JSON from content
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        # Try to fix common JSON issues
        # Remove trailing commas before closing braces/brackets
        import re
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        
        generated_data = json.loads(content)
        
        # Update dungeon story
        if generated_data.get('story'):
            dungeon.story = generated_data['story']
        
        # Create monsters
        for monster_data in generated_data.get('monsters', []):
            monster = MonsterCreate(dungeon_id=dungeon_id, **monster_data)
            crud.create_monster(db, monster)
        
        # Create NPCs
        for npc_data in generated_data.get('npcs', []):
            npc = NPCCreate(dungeon_id=dungeon_id, **npc_data)
            crud.create_npc(db, npc)
        
        # Create items
        for item_data in generated_data.get('items', []):
            item = ItemCreate(dungeon_id=dungeon_id, **item_data)
            crud.create_item(db, item)
        
        return GenerateContentResponse(
            success=True,
            message="Content generated successfully",
            stats={
                "monsters": len(generated_data.get('monsters', [])),
                "npcs": len(generated_data.get('npcs', [])),
                "items": len(generated_data.get('items', []))
            }
        )
        
    except json.JSONDecodeError as e:
        # Log the problematic content for debugging
        import logging
        logging.error(f"Failed to parse JSON. Content: {content[:500]}...")
        logging.error(f"JSON Error: {str(e)}")
        logging.error(f"Raw response saved to: {raw_file_path}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse AI response: {str(e)}. Raw response saved to {raw_file_path}. You can retry parsing later."
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/dungeons/{dungeon_id}/generate-monsters", response_model=GenerateContentResponse)
def generate_monsters(
    dungeon_id: str,
    request: GenerateMonstersRequest,
    db: Session = Depends(get_db)
):
    """Generate monsters for dungeon using AI"""
    from app.models import TimelineEvent
    
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dungeon not found")
    
    # Build context
    context = f"副本名稱：{dungeon.name}\n難度：{dungeon.difficulty}\n"
    if dungeon.description:
        context += f"描述：{dungeon.description}\n"
    if dungeon.story:
        context += f"背景故事：{dungeon.story}\n"
    
    if dungeon.base_event_id:
        event = db.query(TimelineEvent).filter_by(event_id=dungeon.base_event_id).first()
        if event:
            context += f"\n基準事件：{event.title}\n{event.description}\n"
    
    # Determine monster distribution
    if request.include_boss:
        boss_count = 1
        elite_count = max(2, request.count // 4)
        normal_count = request.count - boss_count - elite_count
    else:
        boss_count = 0
        elite_count = max(2, request.count // 3)
        normal_count = request.count - elite_count
    
    prompt = f"""你是 Minecraft 副本設計師。根據以下副本信息設計 {request.count} 個怪物。

{context}

請生成 JSON 格式的怪物列表（只返回 JSON，不要其他文字）：

{{
  "monsters": [
    {{
      "id": "唯一ID",
      "name": "怪物名稱",
      "type": "小怪/菁英怪/Boss",
      "story": "怪物背景故事（100-150字）",
      "description": "外觀和行為描述",
      "health": 血量數值,
      "attack": 攻擊力,
      "defense": 防禦力,
      "abilities": [{{"name": "技能名", "description": "技能描述", "cooldown": 冷卻秒數}}],
      "spawn_location": "生成位置",
      "spawn_conditions": "生成條件"
    }}
  ]
}}

要求：
- 生成 {normal_count} 個小怪、{elite_count} 個菁英怪{"、1 個 Boss" if request.include_boss else ""}
- 每個怪物要有獨特的 ID
- Boss 血量 800-1200，菁英怪 400-600，小怪 50-150
- 確保 JSON 格式正確，不要 trailing commas
- 只返回純 JSON"""
    
    try:
        client = anthropic.Anthropic(api_key=request.api_key)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        raw_content = message.content[0].text.strip()
        
        # Save raw response
        os.makedirs("ai_responses", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_file_path = f"ai_responses/dungeon_{dungeon_id}_monsters_{timestamp}.txt"
        with open(raw_file_path, "w", encoding="utf-8") as f:
            f.write(raw_content)
        
        # Parse JSON
        content = raw_content
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        data = json.loads(content)
        
        # Create monsters
        count = 0
        for monster_data in data.get('monsters', []):
            monster = MonsterCreate(dungeon_id=dungeon_id, **monster_data)
            crud.create_monster(db, monster)
            count += 1
        
        return GenerateContentResponse(
            success=True,
            message=f"成功生成 {count} 個怪物",
            stats={"monsters": count},
            raw_file=raw_file_path
        )
        
    except json.JSONDecodeError as e:
        import logging
        logging.error(f"Failed to parse JSON: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"JSON 解析失敗: {str(e)}。原始內容已保存到 {raw_file_path}"
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/dungeons/{dungeon_id}/generate-npcs", response_model=GenerateContentResponse)
def generate_npcs(
    dungeon_id: str,
    request: GenerateNPCsRequest,
    db: Session = Depends(get_db)
):
    """Generate NPCs for dungeon using AI"""
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dungeon not found")
    
    context = f"副本名稱：{dungeon.name}\n難度：{dungeon.difficulty}\n"
    if dungeon.story:
        context += f"背景故事：{dungeon.story}\n"
    
    prompt = f"""你是 Minecraft 副本設計師。根據以下副本信息設計 {request.count} 個 NPC。

{context}

請生成 JSON 格式的 NPC 列表（只返回 JSON）：

{{
  "npcs": [
    {{
      "id": "唯一ID",
      "name": "NPC名稱",
      "role": "商人/守衛/任務給予者/其他",
      "story": "NPC背景故事（100-150字）",
      "description": "外觀和性格描述",
      "dialogue": [{{"trigger": "觸發條件", "text": "對話內容"}}],
      "location": "所在位置",
      "trades": [{{"give": "玩家給予物品", "quantity_give": 1, "receive": "NPC給予物品", "quantity_receive": 1}}]
    }}
  ]
}}

要求：
- 每個 NPC 要有獨特的 ID 和個性
- 至少包含 1 個商人、1 個任務給予者
- 確保 JSON 格式正確"""
    
    try:
        client = anthropic.Anthropic(api_key=request.api_key)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        raw_content = message.content[0].text.strip()
        
        os.makedirs("ai_responses", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_file_path = f"ai_responses/dungeon_{dungeon_id}_npcs_{timestamp}.txt"
        with open(raw_file_path, "w", encoding="utf-8") as f:
            f.write(raw_content)
        
        content = raw_content
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        data = json.loads(content)
        
        count = 0
        for npc_data in data.get('npcs', []):
            npc = NPCCreate(dungeon_id=dungeon_id, **npc_data)
            crud.create_npc(db, npc)
            count += 1
        
        return GenerateContentResponse(
            success=True,
            message=f"成功生成 {count} 個 NPC",
            stats={"npcs": count},
            raw_file=raw_file_path
        )
        
    except json.JSONDecodeError as e:
        import logging
        logging.error(f"Failed to parse JSON: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"JSON 解析失敗: {str(e)}。原始內容已保存到 {raw_file_path}"
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/dungeons/{dungeon_id}/generate-items", response_model=GenerateContentResponse)
def generate_items(
    dungeon_id: str,
    request: GenerateItemsRequest,
    db: Session = Depends(get_db)
):
    """Generate items for dungeon using AI"""
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dungeon not found")
    
    context = f"副本名稱：{dungeon.name}\n難度：{dungeon.difficulty}\n"
    if dungeon.story:
        context += f"背景故事：{dungeon.story}\n"
    
    prompt = f"""你是 Minecraft 副本設計師。根據以下副本信息設計 {request.count} 個物品。

{context}

請生成 JSON 格式的物品列表（只返回 JSON）：

{{
  "items": [
    {{
      "id": "唯一ID",
      "name": "物品名稱",
      "type": "武器/防具/消耗品/材料/其他",
      "rarity": "普通/稀有/史詩/傳說",
      "story": "物品背景故事（80-120字）",
      "description": "物品效果說明",
      "lore": "物品傳說",
      "stats": {{"攻擊": 10, "防禦": 5}},
      "effects": [{{"name": "效果名", "description": "效果描述", "duration": 10}}],
      "acquisition_method": "Boss掉落/NPC交易/任務獎勵"
    }}
  ]
}}

要求：
- 包含武器、防具、消耗品和材料
- 稀有度分佈：60% 普通、30% 稀有、8% 史詩、2% 傳說
- 確保 JSON 格式正確"""
    
    try:
        client = anthropic.Anthropic(api_key=request.api_key)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        raw_content = message.content[0].text.strip()
        
        os.makedirs("ai_responses", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_file_path = f"ai_responses/dungeon_{dungeon_id}_items_{timestamp}.txt"
        with open(raw_file_path, "w", encoding="utf-8") as f:
            f.write(raw_content)
        
        content = raw_content
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        data = json.loads(content)
        
        count = 0
        for item_data in data.get('items', []):
            item = ItemCreate(dungeon_id=dungeon_id, **item_data)
            crud.create_item(db, item)
            count += 1
        
        return GenerateContentResponse(
            success=True,
            message=f"成功生成 {count} 個物品",
            stats={"items": count},
            raw_file=raw_file_path
        )
        
    except json.JSONDecodeError as e:
        import logging
        logging.error(f"Failed to parse JSON: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"JSON 解析失敗: {str(e)}。原始內容已保存到 {raw_file_path}"
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/dungeons/{dungeon_id}/generate-quests", response_model=GenerateContentResponse)
def generate_quests(
    dungeon_id: str,
    request: GenerateQuestsRequest,
    db: Session = Depends(get_db)
):
    """Generate quests for a dungeon using Claude AI"""
    import json
    import re
    from datetime import datetime
    
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    
    # Get base context
    event = storyline_crud.get_event(dungeon.base_event_id) if dungeon.base_event_id else None
    
    # Get storyline from database directly
    storyline = None
    if dungeon.base_storyline_id:
        from app.models.database import Storyline
        storyline = db.query(Storyline).filter(Storyline.id == dungeon.base_storyline_id).first()
    
    # Build context
    context = f"""
# 副本資訊
名稱: {dungeon.name}
描述: {dungeon.description}
難度: {dungeon.difficulty}
建議等級: {dungeon.recommended_level}
"""
    
    if event:
        context += f"\n# 基礎事件\n名稱: {event.title}\n描述: {event.description}\n時間: {event.timestamp}\n"
    
    if storyline:
        context += f"\n# 故事線\n名稱: {storyline.name}\n描述: {storyline.description}\n"
    
    # Get existing NPCs for quest givers
    existing_npcs = dungeon.npcs or []
    if existing_npcs:
        context += f"\n# 現有 NPC（可作為任務給予者）\n"
        for npc in existing_npcs:
            context += f"- {npc.name} ({npc.role}): {npc.description}\n"
    
    # Build AI prompt
    prompt = f"""{context}

請為這個副本生成 {request.count} 個任務。任務類型應該多樣化，包括：
- 主線任務（推進故事）
- 支線任務（探索、收集、擊殺）
- 日常任務（可重複）
- 挑戰任務（困難目標）

請以 JSON 格式回應，結構如下：
{{
  "quests": [
    {{
      "name": "任務名稱",
      "description": "任務描述",
      "quest_type": "主線/支線/日常/挑戰",
      "quest_giver": "任務給予者名稱（NPC）",
      "objectives": ["目標1", "目標2", "目標3"],
      "rewards": {{
        "exp": 數字,
        "gold": 數字,
        "items": ["物品1", "物品2"]
      }},
      "requirements": {{
        "level": 數字,
        "previous_quests": ["前置任務名稱"]
      }},
      "story": "任務背景故事"
    }}
  ]
}}

確保：
1. 至少有 1 個主線任務串連副本故事
2. 任務目標具體明確
3. 獎勵與難度相符
4. 任務間有合理的前後關係
5. 如果有現有 NPC，優先使用作為任務給予者

只回應 JSON，不要其他說明文字。"""

    try:
        # Call Claude API
        import anthropic
        client = anthropic.Anthropic(api_key=request.api_key)
        
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        raw_content = message.content[0].text
        
        # Save raw response
        os.makedirs("ai_responses", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_file = f"ai_responses/dungeon_{dungeon_id}_quests_{timestamp}.txt"
        with open(raw_file, "w", encoding="utf-8") as f:
            f.write(raw_content)
        
        # Parse response
        content = raw_content
        
        # Remove markdown code blocks
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        # Extract JSON
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        # Clean up common JSON issues
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        content = re.sub(r'[\x00-\x1f]', '', content)
        
        data = json.loads(content)
        
        # Create quests
        quest_count = 0
        for quest_data in data.get("quests", []):
            # Convert objectives from list of strings to list of dicts
            objectives = []
            for obj in quest_data.get("objectives", []):
                if isinstance(obj, str):
                    objectives.append({"type": "generic", "description": obj})
                else:
                    objectives.append(obj)
            
            # Convert rewards from dict to list of dicts
            rewards_list = []
            rewards_data = quest_data.get("rewards", {})
            if isinstance(rewards_data, dict):
                if "exp" in rewards_data:
                    rewards_list.append({"type": "exp", "amount": rewards_data["exp"]})
                if "gold" in rewards_data:
                    rewards_list.append({"type": "gold", "amount": rewards_data["gold"]})
                if "items" in rewards_data:
                    for item in rewards_data.get("items", []):
                        rewards_list.append({"type": "item", "item_name": item})
            
            # Determine quest type (daily/weekly)
            quest_type = "daily" if quest_data.get("quest_type", "支線") == "日常" else "weekly"
            
            crud.create_quest(
                db=db,
                quest=QuestCreate(
                    dungeon_id=dungeon_id,
                    title=quest_data.get("name", "未命名任務"),
                    description=quest_data.get("description", ""),
                    type=quest_type,
                    objectives=objectives,
                    rewards=rewards_list,
                    cooldown_hours=24,
                    is_active=True
                )
            )
            quest_count += 1
        
        return GenerateContentResponse(
            success=True,
            message=f"成功生成 {quest_count} 個任務",
            stats={
                "quests": quest_count
            },
            raw_file=raw_file
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/dungeons/{dungeon_id}/reparse")
def reparse_ai_response(
    dungeon_id: str,
    file_path: str,
    db: Session = Depends(get_db)
):
    """Re-parse a saved AI response file"""
    import os
    
    dungeon = crud.get_dungeon(db, dungeon_id)
    if not dungeon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dungeon not found"
        )
    
    if not os.path.exists(file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File not found: {file_path}"
        )
    
    try:
        # Read saved raw content
        with open(file_path, "r", encoding="utf-8") as f:
            raw_content = f.read()
        
        content = raw_content
        
        # Remove markdown code blocks if present
        if content.startswith('```json'):
            content = content[7:]
        elif content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        
        # Extract JSON from content
        json_match = content.find('{')
        json_end = content.rfind('}') + 1
        if json_match != -1 and json_end > json_match:
            content = content[json_match:json_end]
        
        # Try to fix common JSON issues
        import re
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        
        generated_data = json.loads(content)
        
        # Update dungeon story
        if generated_data.get('story'):
            dungeon.story = generated_data['story']
        
        # Create monsters
        for monster_data in generated_data.get('monsters', []):
            monster = MonsterCreate(dungeon_id=dungeon_id, **monster_data)
            crud.create_monster(db, monster)
        
        # Create NPCs
        for npc_data in generated_data.get('npcs', []):
            npc = NPCCreate(dungeon_id=dungeon_id, **npc_data)
            crud.create_npc(db, npc)
        
        # Create items
        for item_data in generated_data.get('items', []):
            item = ItemCreate(dungeon_id=dungeon_id, **item_data)
            crud.create_item(db, item)
        
        return GenerateContentResponse(
            success=True,
            message="Content re-parsed and created successfully",
            stats={
                "monsters": len(generated_data.get('monsters', [])),
                "npcs": len(generated_data.get('npcs', [])),
                "items": len(generated_data.get('items', []))
            }
        )
        
    except json.JSONDecodeError as e:
        import logging
        logging.error(f"Failed to parse JSON. Content: {content[:500]}...")
        logging.error(f"JSON Error: {str(e)}")
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to parse AI response: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/dungeons/{dungeon_id}/ai-responses")
def list_ai_responses(dungeon_id: str):
    """List all saved AI response files for a dungeon"""
    import os
    import glob
    
    pattern = f"ai_responses/dungeon_{dungeon_id}_*.txt"
    files = glob.glob(pattern)
    
    results = []
    for file_path in sorted(files, reverse=True):  # Most recent first
        stat = os.stat(file_path)
        results.append({
            "file_path": file_path,
            "file_name": os.path.basename(file_path),
            "size_bytes": stat.st_size,
            "created_at": stat.st_ctime
        })
    
    return {
        "dungeon_id": dungeon_id,
        "files": results,
        "count": len(results)
    }


# ============ Monster Endpoints ============
@router.get("/monsters/{monster_id}", response_model=MonsterResponse)
def get_monster(monster_id: str, db: Session = Depends(get_db)):
    """Get monster by ID"""
    monster = crud.get_monster(db, monster_id)
    if not monster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monster not found"
        )
    return monster


@router.put("/monsters/{monster_id}", response_model=MonsterResponse)
def update_monster(
    monster_id: str,
    monster: MonsterUpdate,
    db: Session = Depends(get_db)
):
    """Update monster"""
    updated_monster = crud.update_monster(db, monster_id, monster)
    if not updated_monster:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Monster not found"
        )
    return updated_monster


# ============ NPC Endpoints ============
@router.get("/npcs/{npc_id}", response_model=NPCResponse)
def get_npc(npc_id: str, db: Session = Depends(get_db)):
    """Get NPC by ID"""
    npc = crud.get_npc(db, npc_id)
    if not npc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NPC not found"
        )
    return npc


@router.put("/npcs/{npc_id}", response_model=NPCResponse)
def update_npc(
    npc_id: str,
    npc: NPCUpdate,
    db: Session = Depends(get_db)
):
    """Update NPC"""
    updated_npc = crud.update_npc(db, npc_id, npc)
    if not updated_npc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="NPC not found"
        )
    return updated_npc


# ============ Item Endpoints ============
@router.get("/items/{item_id}", response_model=ItemResponse)
def get_item(item_id: str, db: Session = Depends(get_db)):
    """Get item by ID"""
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    return item


@router.put("/items/{item_id}", response_model=ItemResponse)
def update_item(
    item_id: str,
    item: ItemUpdate,
    db: Session = Depends(get_db)
):
    """Update item"""
    updated_item = crud.update_item(db, item_id, item)
    if not updated_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
    return updated_item


# ============ Element Endpoints ============
@router.get("/elements", response_model=List[ElementResponse])
def list_elements(db: Session = Depends(get_db)):
    """Get all elements"""
    return crud.get_elements(db)


@router.get("/elements/{element_id}", response_model=ElementResponse)
def get_element(element_id: str, db: Session = Depends(get_db)):
    """Get element by ID"""
    element = crud.get_element(db, element_id)
    if not element:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Element not found"
        )
    return element


@router.post("/elements", response_model=ElementResponse, status_code=status.HTTP_201_CREATED)
def create_element(element: ElementCreate, db: Session = Depends(get_db)):
    """Create new element"""
    return crud.create_element(db, element)


@router.put("/elements/{element_id}", response_model=ElementResponse)
def update_element(
    element_id: str,
    element: ElementUpdate,
    db: Session = Depends(get_db)
):
    """Update element"""
    updated_element = crud.update_element(db, element_id, element)
    if not updated_element:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Element not found"
        )
    return updated_element


@router.delete("/elements/{element_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_element(element_id: str, db: Session = Depends(get_db)):
    """Delete element"""
    success = crud.delete_element(db, element_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Element not found"
        )
    return None


# ============ Quest Endpoints ============
@router.get("/quests/{quest_id}", response_model=QuestResponse)
def get_quest(quest_id: str, db: Session = Depends(get_db)):
    """Get quest by ID"""
    quest = crud.get_quest(db, quest_id)
    if not quest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quest not found"
        )
    return quest


@router.get("/dungeons/{dungeon_id}/quests", response_model=List[QuestResponse])
def list_dungeon_quests(
    dungeon_id: str,
    db: Session = Depends(get_db)
):
    """Get all quests for a dungeon"""
    return crud.get_quests(db, dungeon_id=dungeon_id)


@router.post("/dungeons/{dungeon_id}/quests", response_model=QuestResponse, status_code=status.HTTP_201_CREATED)
def create_quest_endpoint(
    dungeon_id: str,
    quest: QuestCreate,
    db: Session = Depends(get_db)
):
    """Create new quest for dungeon"""
    quest.dungeon_id = dungeon_id
    return crud.create_quest(db, quest)


@router.put("/quests/{quest_id}", response_model=QuestResponse)
def update_quest_endpoint(
    quest_id: str,
    quest: QuestUpdate,
    db: Session = Depends(get_db)
):
    """Update quest"""
    updated_quest = crud.update_quest(db, quest_id, quest)
    if not updated_quest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quest not found"
        )
    return updated_quest


@router.delete("/quests/{quest_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quest_endpoint(quest_id: str, db: Session = Depends(get_db)):
    """Delete quest"""
    success = crud.delete_quest(db, quest_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Quest not found"
        )
    return None
