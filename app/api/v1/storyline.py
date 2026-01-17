"""
Storyline and Timeline API endpoints
"""
from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from app.schemas.storyline import (
    WorldStateBase,
    WorldStateResponse,
    TimelineEventCreate,
    TimelineEventResponse,
    GeneratePromptRequest,
    ClaudeRequest,
    TimelineMapModel,
    RegenerateStoryRequest,
    StorylineSummaryRequest
)
from app.crud import storyline as crud
from story_manager_db import WorldState, TimelineEvent
from database import SessionLocal, Storyline, TimelineEvent as TimelineEventDB
import anthropic
import httpx
import json

router = APIRouter()


# World State endpoints
@router.get("/world-state")
def get_world_state():
    """Get world state"""
    world_state = crud.get_world_state()
    if not world_state:
        raise HTTPException(status_code=404, detail="World state not initialized")
    return world_state.to_dict()


@router.post("/world-state")
def set_world_state(world_state: WorldStateBase):
    """Set world state"""
    try:
        ws = WorldState(**world_state.dict())
        crud.set_world_state(ws)
        return {"success": True, "message": "World state updated"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Timeline endpoints
@router.get("/timeline")
def get_timeline():
    """Get all timeline events"""
    events = crud.get_timeline()
    return [event.to_dict() for event in events]


@router.post("/timeline", status_code=status.HTTP_201_CREATED)
def add_timeline_event(event: TimelineEventCreate):
    """Add timeline event"""
    try:
        te = TimelineEvent(**event.dict())
        crud.add_event(te)
        return {"success": True, "message": "Event added", "event": te.to_dict()}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/delete-event/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: str):
    """Delete timeline event"""
    crud.delete_event(event_id)
    return {"success": True, "message": "Event deleted"}


@router.put("/timeline/{event_id}")
def update_event(event_id: str, updates: Dict[str, Any]):
    """Update timeline event"""
    try:
        crud.update_event(event_id, updates)
        return {"success": True, "message": "Event updated"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Facts endpoints
@router.get("/facts")
def get_facts():
    """Get immutable facts"""
    facts = crud.get_immutable_facts()
    return {"facts": facts}


# Prompt generation
@router.post("/generate-prompt")
def generate_prompt(request: GeneratePromptRequest):
    """Generate prompt from context"""
    try:
        user_request = request.request
        prompt_type = request.type
        
        if prompt_type == 'generate':
            prompt = crud.get_generation_prompt(user_request)
        elif prompt_type == 'suggest':
            prompt = crud.get_suggestion_prompt(user_request)
        elif prompt_type == 'validate':
            prompt = crud.validate_plot_prompt(user_request)
        else:
            raise HTTPException(status_code=400, detail="Invalid prompt type")
        
        return {"prompt": prompt}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Stats
@router.get("/stats")
def get_stats():
    """Get timeline statistics"""
    try:
        db_stats = crud.get_stats()
        timeline = crud.get_timeline()
        
        stats = {
            "total_events": db_stats['total_events'],
            "total_facts": db_stats['total_facts'],
            "world_initialized": crud.get_world_state() is not None,
            "event_types": {}
        }
        
        for event in timeline:
            event_type = event.event_type
            stats["event_types"][event_type] = stats["event_types"].get(event_type, 0) + 1
        
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Export/Import
@router.get("/export")
def export_data():
    """Export all data"""
    try:
        world_state = crud.get_world_state()
        events = crud.get_timeline()
        facts = crud.get_immutable_facts()
        
        return {
            "world_state": world_state.to_dict() if world_state else None,
            "timeline": [event.to_dict() for event in events],
            "facts": facts
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/import")
def import_data(data: Dict[str, Any]):
    """Import data"""
    try:
        if "world_state" in data and data["world_state"]:
            ws = WorldState(**data["world_state"])
            crud.set_world_state(ws)
        
        if "timeline" in data:
            for event_data in data["timeline"]:
                te = TimelineEvent(**event_data)
                crud.add_event(te)
        
        return {"success": True, "message": "Data imported"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Claude AI
@router.post("/claude")
async def call_claude(request: ClaudeRequest):
    """Call Claude AI"""
    try:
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
                raise HTTPException(status_code=response.status_code, detail=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Timeline map
@router.get("/timeline-map")
def get_timeline_map():
    """Get timeline map data"""
    try:
        storylines = crud.get_storylines()
        timeline = crud.get_timeline()
        events = [event.to_dict() for event in timeline]
        
        for i, event in enumerate(events):
            if not event.get('position'):
                event['position'] = {'x': 100 + (i % 5) * 300, 'y': 100 + (i // 5) * 200}
        
        connections = crud.get_connections()
        
        return {"storylines": storylines, "events": events, "connections": connections}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/timeline-map")
def update_timeline_map(data: TimelineMapModel):
    """Update timeline map"""
    try:
        for map_event in data.events:
            event_id = map_event.get('event_id')
            existing_event = crud.get_event(event_id)
            
            if existing_event:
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
                crud.update_event(event_id, updates)
            else:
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
                    crud.add_event(new_event)
                except Exception as e:
                    print(f"Error adding event {event_id}: {e}")
        
        return {"success": True, "message": "Timeline map saved"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/regenerate-story")
async def regenerate_story(request: RegenerateStoryRequest):
    """Regenerate story"""
    try:
        prompt = f"""根據以下時間線重新整理故事:

{json.dumps(request.timeline_data, ensure_ascii=False, indent=2)}

生成完整故事摘要、每條故事線敘述、交叉點說明。"""
        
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
                return {"success": True, "story": result['content'][0]['text']}
            else:
                raise HTTPException(status_code=response.status_code, detail=response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Event connections
@router.get("/event-connections")
def get_event_connections():
    """Get connections"""
    try:
        return {"connections": crud.get_connections()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/event-connections")
def create_event_connection(data: Dict[str, Any]):
    """Create connection"""
    try:
        crud.create_event_connection(
            data["from_event"],
            data["to_event"],
            data.get("connection_type", "leads_to")
        )
        return {"success": True, "message": "Connection created"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/event-connections/{from_event}/{to_event}")
def delete_event_connection(from_event: str, to_event: str):
    """Delete connection"""
    try:
        crud.delete_event_connection(from_event, to_event)
        return {"success": True, "message": "Connection deleted"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# Storyline summary
@router.get("/storyline/{storyline_id}/summary")
def get_storyline_summary(storyline_id: str):
    """Get summary"""
    session = None
    try:
        session = SessionLocal()
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        return {"storyline_id": storyline_id, "name": storyline.name, "summary": storyline.summary or ""}
    finally:
        if session:
            session.close()


@router.post("/storyline/{storyline_id}/summary")
def generate_storyline_summary(storyline_id: str, request: StorylineSummaryRequest):
    """Generate summary"""
    session = None
    try:
        if not request.api_key:
            raise HTTPException(status_code=400, detail="API key required")
        
        session = SessionLocal()
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        events = session.query(TimelineEventDB).filter_by(storyline_id=storyline_id).order_by(TimelineEventDB.timestamp).all()
        if not events:
            raise HTTPException(status_code=400, detail="No events found")
        
        events_text = "\n\n".join([
            f"事件 {i+1}: {e.title}\n時間: {e.timestamp}\n描述: {e.description}"
            for i, e in enumerate(events)
        ])
        
        prompt = f"根據以下事件生成故事摘要:\n\n{events_text}"
        
        client = anthropic.Anthropic(api_key=request.api_key)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        summary = message.content[0].text.strip()
        storyline.summary = summary
        session.commit()
        
        return {"success": True, "storyline_id": storyline_id, "summary": summary}
    finally:
        if session:
            session.close()


@router.put("/storyline/{storyline_id}/summary")
def update_storyline_summary(storyline_id: str, request: StorylineSummaryRequest):
    """Update summary"""
    session = None
    try:
        if request.summary is None:
            raise HTTPException(status_code=400, detail="Summary required")
        
        session = SessionLocal()
        storyline = session.query(Storyline).filter_by(id=storyline_id).first()
        if not storyline:
            raise HTTPException(status_code=404, detail="Storyline not found")
        
        storyline.summary = request.summary
        session.commit()
        
        return {"success": True, "message": "Summary updated"}
    finally:
        if session:
            session.close()
