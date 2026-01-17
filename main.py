"""
FastAPI Main Application - Story Weaver
Clean architecture with best practices
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.core.config import settings
from app.api.v1 import api_router
from story_manager_db import StoryManagerDB, WorldState, TimelineEvent, EventType

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


def initialize_example_data():
    """Initialize example data if not exists"""
    manager = StoryManagerDB()
    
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
        
        # Add initial event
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
        
        print("✓ Example data initialized")


@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    # Create static directory
    os.makedirs('static', exist_ok=True)
    
    # Initialize example data
    initialize_example_data()
    
    print("\n" + "="*70)
    print("🚀 Story Weaver Server Starting".center(70))
    print("="*70)
    print(f"\n📡 Server Info:")
    print(f"   URL: http://{settings.HOST}:{settings.PORT}")
    print(f"   API Docs: http://{settings.HOST}:{settings.PORT}/api/docs")
    print(f"\n💡 Available Systems:")
    print(f"   Story System: /api/world-state, /api/timeline, /api/facts")
    print(f"   Dungeon System: /api/dungeons, /api/monsters, /api/npcs, /api/items")
    print(f"\n📚 Documentation:")
    print(f"   Swagger UI: http://{settings.HOST}:{settings.PORT}/api/docs")
    print(f"   ReDoc: http://{settings.HOST}:{settings.PORT}/api/redoc")
    print("\nPress Ctrl+C to stop server")
    print("="*70 + "\n")


@app.get("/")
async def root():
    """Serve frontend index.html"""
    static_index = "static/index.html"
    if os.path.exists(static_index):
        from fastapi.responses import FileResponse
        return FileResponse(static_index)
    return {"message": "Story Weaver API", "version": settings.VERSION, "docs": "/api/docs"}


# Static files - mount to /static instead of root
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
