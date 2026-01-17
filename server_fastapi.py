"""
FastAPI Web Server for Story Weaver
提供 REST API 和靜態檔案服務
"""

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import json
import os
from story_manager_db import (
    StoryManagerDB, WorldState, TimelineEvent, EventType
)

app = FastAPI(title="Story Weaver API", version="2.0.0")

# CORS 設置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 註冊 API v1 路由（必須在 StaticFiles mount 之前）
from app.api.v1 import api_router
app.include_router(api_router, prefix="/api")

# 初始化故事管理器（使用 PostgreSQL）
manager = StoryManagerDB()

# Pydantic 模型
class WorldStateModel(BaseModel):
    world_name: str
    current_era: str
    active_factions: List[str]
    key_characters: Dict[str, str]
    important_locations: Optional[Dict[str, str]] = None
    ongoing_conflicts: List[str]
    established_rules: Optional[List[str]] = None

class TimelineEventModel(BaseModel):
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

class ClaudeRequest(BaseModel):
    api_key: str
    prompt: str

class GeneratePromptRequest(BaseModel):
    request: str
    type: str = "generate"

class TimelineMapModel(BaseModel):
    storylines: List[Dict[str, Any]]
    events: List[Dict[str, Any]]
    connections: List[Dict[str, Any]]

class RegenerateStoryRequest(BaseModel):
    api_key: str
    timeline_data: Dict[str, Any]

# 根路由
@app.get("/")
async def root():
    """重定向到主頁"""
    return FileResponse("static/index.html")

# 世界狀態 API
@app.get("/api/world-state")
async def get_world_state():
    """獲取世界狀態"""
    world_state = manager.get_world_state()
    if not world_state:
        raise HTTPException(status_code=404, detail="World state not initialized")
    
    return world_state.to_dict()

@app.post("/api/world-state")
async def set_world_state(world_state: WorldStateModel):
    """設定世界狀態"""
    try:
        ws = WorldState(**world_state.dict())
        manager.set_world_state(ws)
        return {"success": True, "message": "World state updated"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 時間線 API
@app.get("/api/timeline")
async def get_timeline():
    """獲取時間線"""
    timeline = manager.get_timeline()
    return [event.to_dict() for event in timeline]

@app.post("/api/timeline")
async def add_event(event: TimelineEventModel):
    """添加事件到時間線"""
    try:
        evt = TimelineEvent(**event.dict())
        manager.add_event(evt)
        return {
            "success": True,
            "message": "Event added",
            "event": evt.to_dict()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.delete("/api/delete-event/{event_id}")
async def delete_event(event_id: str):
    """刪除事件"""
    manager.delete_event(event_id)
    return {"success": True, "message": "Event deleted"}

@app.put("/api/timeline/{event_id}")
async def update_event(event_id: str, updates: Dict[str, Any]):
    """更新事件"""
    try:
        manager.update_event(event_id, updates)
        return {"success": True, "message": "Event updated"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# 事實 API
@app.get("/api/facts")
async def get_facts():
    """獲取已確立的事實"""
    return manager.get_immutable_facts()

# 提示詞生成 API
@app.post("/api/generate-prompt")
async def generate_prompt(request: GeneratePromptRequest):
    """生成 LLM 提示詞"""
    user_request = request.request
    prompt_type = request.type
    
    if prompt_type == 'generate':
        prompt = manager.get_generation_prompt(user_request)
    elif prompt_type == 'suggest':
        prompt = manager.get_suggestion_prompt(user_request)
    elif prompt_type == 'validate':
        prompt = manager.validate_plot_prompt(user_request)
    else:
        raise HTTPException(status_code=400, detail="Invalid prompt type")
    
    return {"prompt": prompt}

# 統計 API
@app.get("/api/stats")
async def get_stats():
    """獲取統計資訊"""
    db_stats = manager.get_stats()
    timeline = manager.get_timeline()
    
    stats = {
        "total_events": db_stats['total_events'],
        "total_facts": db_stats['total_facts'],
        "world_initialized": manager.get_world_state() is not None,
        "event_types": {}
    }
    
    # 統計事件類型
    for event in timeline:
        event_type = event.event_type
        stats["event_types"][event_type] = stats["event_types"].get(event_type, 0) + 1
    
    return stats

# 匯出/匯入 API
@app.get("/api/export")
async def export_data():
    """匯出所有數據"""
    world_state = manager.get_world_state()
    timeline = manager.get_timeline()
    facts = manager.get_immutable_facts()
    
    data = {
        "world_state": world_state.to_dict() if world_state else None,
        "timeline": [event.to_dict() for event in timeline],
        "facts": facts
    }
    return data

@app.post("/api/import")
async def import_data(data: Dict[str, Any]):
    """匯入數據"""
    try:
        # 匯入世界狀態
        if data.get('world_state'):
            world_state = WorldState(**data['world_state'])
            manager.set_world_state(world_state)
        
        # 匯入時間線
        if data.get('timeline'):
            for event_data in data['timeline']:
                event = TimelineEvent(**event_data)
                manager.add_event(event)
        
        return {"success": True, "message": "Data imported successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# Claude API 代理
@app.post("/api/claude")
async def claude_proxy(request: ClaudeRequest):
    """代理 Claude API 請求 - 避免 CORS 問題"""
    try:
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": request.api_key,
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 2000,
                    "messages": [{"role": "user", "content": request.prompt}]
                },
                timeout=60.0
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=response.text
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 時間線地圖 API
@app.get("/api/timeline-map")
async def get_timeline_map():
    """獲取時間線地圖數據（從數據庫同步）"""
    # 從數據庫獲取故事線
    storylines = manager.get_storylines()
    
    # 從數據庫獲取所有事件
    timeline = manager.get_timeline()
    events = [event.to_dict() for event in timeline]
    
    # 為沒有位置的事件分配預設位置
    for i, event in enumerate(events):
        if not event.get('position'):
            event['position'] = {'x': 100 + (i % 5) * 300, 'y': 100 + (i // 5) * 200}
    
    # 從數據庫獲取連接
    connections = manager.get_connections()
    
    return {
        "storylines": storylines,
        "events": events,
        "connections": connections
    }

@app.post("/api/timeline-map")
async def save_timeline_map(data: TimelineMapModel):
    """保存時間線地圖數據並同步到數據庫"""
    try:
        # 更新或添加事件
        for map_event in data.events:
            event_id = map_event.get('event_id')
            existing_event = manager.get_event(event_id)
            
            if existing_event:
                # 更新現有事件
                updates = {
                    'position': map_event.get('position', {'x': 100, 'y': 100}),
                    'storyline_id': map_event.get('storyline_id', 'main'),
                    'title': map_event.get('title', existing_event.title),
                    'description': map_event.get('description', existing_event.description),
                    'event_type': map_event.get('type', existing_event.event_type),
                    'timestamp': map_event.get('timestamp', existing_event.timestamp),
                    'characters_involved': map_event.get('characters_involved', existing_event.characters_involved),
                    'locations': map_event.get('locations', existing_event.locations),
                    'tags': map_event.get('tags', existing_event.tags)
                }
                manager.update_event(event_id, updates)
            else:
                # 新事件，添加到數據庫
                try:
                    new_event = TimelineEvent(
                        event_id=event_id,
                        timestamp=map_event.get('timestamp', ''),
                        event_type=map_event.get('type', '重大事件'),
                        title=map_event.get('title', ''),
                        description=map_event.get('description', ''),
                        characters_involved=map_event.get('characters_involved', []),
                        locations=map_event.get('locations', []),
                        consequences=map_event.get('consequences', []),
                        facts_established=map_event.get('facts_established', []),
                        tags=map_event.get('tags', []),
                        storyline_id=map_event.get('storyline_id', 'main'),
                        position=map_event.get('position', {'x': 100, 'y': 100})
                    )
                    manager.add_event(new_event)
                except Exception as e:
                    print(f"Error adding event {event_id}: {e}")
        
        # 清除並重建連接
        # 註：這裡可以優化為只更新變化的連接
        # 暫時簡化為直接使用數據庫中的連接
        
        return {"success": True, "message": "Timeline map saved to database"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/regenerate-story")
async def regenerate_story(request: RegenerateStoryRequest):
    """根據時間線地圖重新整理故事"""
    try:
        import httpx
        
        # 構建提示詞
        prompt = f"""
根據以下時間線地圖的事件順序和連接關係,重新整理成一個連貫的故事敘述:

{json.dumps(request.timeline_data, ensure_ascii=False, indent=2)}

請生成:
1. 完整的故事摘要(考慮所有事件的順序和因果關係)
2. 每條故事線的獨立敘述
3. 故事線之間的交叉點說明
4. 整體故事的時間軸重構

以清晰的 Markdown 格式輸出。
"""
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": request.api_key,
                    "anthropic-version": "2023-06-01"
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 4000,
                    "messages": [{"role": "user", "content": prompt}]
                },
                timeout=120.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "success": True,
                    "story": result['content'][0]['text']
                }
            else:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=response.text
                )
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 初始化範例數據
def initialize_example_data():
    """初始化範例數據"""
    if not manager.get_world_state():
        world = WorldState(
            world_name="埃爾迪亞大陸",
            current_era="新紀元 第1年",
            active_factions=[
                "白銀騎士團 - 守護正義的騎士組織",
                "紅蓮法師塔 - 研究魔法的學者集團",
                "翡翠商會 - 掌控貿易的商人聯盟",
                "暗影刺客工會 - 潛伏於黑暗中的組織"
            ],
            key_characters={
                "亞瑟·聖光": "白銀騎士團團長,傳說中的聖騎士",
                "梅林·星辰": "紅蓮法師塔塔主,最強大的魔法師",
                "艾薇兒·翡翠": "翡翠商會會長,商業天才",
                "影·無名": "暗影刺客工會首領,身份成謎"
            },
            important_locations={
                "聖光堡壘": "白銀騎士團總部",
                "星辰之塔": "紅蓮法師塔所在",
                "自由港": "翡翠商會控制的貿易中心",
                "迷霧之森": "暗影工會的據點",
                "世界樹": "連接天地的巨樹"
            },
            ongoing_conflicts=[
                "各勢力爭奪『創世寶石』的碎片",
                "魔物大軍從北方邊境入侵",
                "騎士團與刺客工會的對立"
            ],
            established_rules=[
                "魔法能量來自世界樹,距離越近魔法越強",
                "玩家是『穿越者』,擁有重生能力",
                "每個滿月之夜,魔物會變得更強大",
                "創世寶石碎片能賦予持有者特殊能力",
                "四大勢力維持著脆弱的平衡"
            ]
        )
        manager.set_world_state(world)
        
        # 添加初始事件
        event = TimelineEvent(
            event_id="E001",
            timestamp="新紀元 第1年 春季第1天",
            event_type=EventType.WORLD_CREATION.value,
            title="穿越者降臨",
            description="世界樹發出耀眼光芒,第一批穿越者降臨埃爾迪亞大陸。四大勢力派出使者前往迎接這些『命運之子』。",
            characters_involved=["亞瑟·聖光", "梅林·星辰", "艾薇兒·翡翠", "影·無名"],
            locations=["世界樹"],
            consequences=[
                "穿越者被各勢力視為改變世界的關鍵",
                "四大勢力開始爭奪穿越者的支持",
                "世界樹的光芒引起了遠方魔物的注意"
            ],
            facts_established=[
                "穿越者擁有不死之身,死後會在世界樹下重生",
                "世界樹是穿越者降臨的入口",
                "四大勢力首次聚集於世界樹下"
            ],
            tags=["起源", "穿越者", "四大勢力"],
            storyline_id="main",
            position={"x": 100, "y": 100}
        )
        manager.add_event(event)
        
        print("✓ 範例數據已初始化")

# 故事線摘要 API
@app.get("/api/storyline/{storyline_id}/summary")
async def get_storyline_summary(storyline_id: str):
    """獲取故事線摘要"""
    session = None
    try:
        from database import SessionLocal, Storyline
        session = SessionLocal()
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        return {
            "storyline_id": storyline_id,
            "name": storyline.name,
            "summary": storyline.summary or ""
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if session:
            session.close()

@app.post("/api/storyline/{storyline_id}/summary")
async def generate_storyline_summary(storyline_id: str, request: Dict[str, Any]):
    """生成故事線摘要"""
    session = None
    try:
        api_key = request.get('api_key')
        if not api_key:
            raise HTTPException(status_code=400, detail="API key required")
        
        from database import SessionLocal, Storyline, TimelineEvent
        session = SessionLocal()
        
        # 獲取故事線
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        # 獲取該故事線的所有事件
        events = session.query(TimelineEvent).filter_by(storyline_id=storyline_id).order_by(TimelineEvent.timestamp).all()
        
        if not events:
            raise HTTPException(status_code=400, detail="No events found for this storyline")
        
        # 構建提示詞
        events_text = "\n\n".join([
            f"事件 {i+1}: {e.title}\n"
            f"時間: {e.timestamp}\n"
            f"類型: {e.event_type}\n"
            f"描述: {e.description}\n"
            f"角色: {', '.join(e.characters_involved) if e.characters_involved else '無'}\n"
            f"地點: {', '.join(e.locations) if e.locations else '無'}"
            for i, e in enumerate(events)
        ])
        
        prompt = f"""你是一個專業的故事編寫助手。請根據以下事件生成一個完整、連貫的故事摘要。

故事線名稱：{storyline.name}

所有事件（按時間順序）：

{events_text}

請生成一個完整的故事摘要（200-500字），要求：
1. 描述整體故事情節和發展脈絡
2. 突出關鍵轉折點和高潮
3. 描述主要角色的行動和成長
4. 保持時間順序的連貫性
5. 確保所有重要事件都被涵蓋
6. 使用生動的敘事語言

這個摘要將作為未來生成新事件的基準，確保故事的一致性。

只返回故事摘要文本，不要其他說明。"""

        # 調用 Claude API
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        summary = message.content[0].text.strip()
        
        # 保存摘要
        storyline.summary = summary
        session.commit()
        
        return {
            "success": True,
            "storyline_id": storyline_id,
            "summary": summary
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if session:
            session.close()

@app.put("/api/storyline/{storyline_id}/summary")
async def update_storyline_summary(storyline_id: str, request: Dict[str, Any]):
    """更新故事線摘要"""
    session = None
    try:
        summary = request.get('summary')
        if summary is None:
            raise HTTPException(status_code=400, detail="Summary required")
        
        from database import SessionLocal, Storyline
        session = SessionLocal()
        
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        storyline.summary = summary
        session.commit()
        
        return {"success": True, "message": "Summary updated"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if session:
            session.close()

# 啟動時初始化
@app.on_event("startup")
async def startup_event():
    """應用啟動時執行"""
    # 創建 static 目錄
    os.makedirs('static', exist_ok=True)
    
    # 初始化範例數據
    initialize_example_data()
    
    print("\n" + "="*70)
    print("🚀 故事編織者服務器啟動中 (FastAPI)".center(70))
    print("="*70)
    print("\n📡 服務器信息:")
    print(f"   地址: http://localhost:3000")
    print(f"   API 文檔: http://localhost:3000/docs")
    print(f"   數據目錄: ./server_story_data/")
    print("\n💡 可用的頁面:")
    print("   主頁: http://localhost:3000")
    print("   時間線地圖: http://localhost:3000/timeline-map.html")
    print("\n💡 API 端點:")
    print("   故事系統: /api/world-state, /api/timeline, /api/facts")
    print("   副本系統: /api/dungeons, /api/monsters, /api/npcs, /api/items")
    print("   完整文檔: http://localhost:3000/docs")
    print("\n按 Ctrl+C 停止服務器")
    print("="*70 + "\n")

# 掛載靜態檔案(必須放在最後)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        "server_fastapi:app",
        host="0.0.0.0",
        port=3000,
        reload=True,
        log_level="info"
    )