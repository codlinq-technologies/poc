"""
Backend API Server for LiveKit Voice Agent
Handles token generation and agent dispatch
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from livekit import api
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="LiveKit Voice Agent API")

# Enable CORS for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Helper function to create LiveKit API instance
def get_livekit_api():
    """Create LiveKit API instance"""
    return api.LiveKitAPI(
        os.getenv("LIVEKIT_URL"),
        os.getenv("LIVEKIT_API_KEY"),
        os.getenv("LIVEKIT_API_SECRET"),
    )


class ConnectRequest(BaseModel):
    room_name: str = "voice-agent-room"
    participant_name: str = "user"


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "LiveKit Voice Agent API is running",
        "livekit_url": os.getenv("LIVEKIT_URL")
    }


@app.post("/connect")
async def connect_to_agent(request: ConnectRequest):
    """
    Create room, dispatch agent, and return access token
    """
    # Create API instance inside the async function
    livekit_api = get_livekit_api()
    
    try:
        room_name = request.room_name
        participant_name = request.participant_name
        
        # Step 1: Create room (or get existing)
        try:
            room = await livekit_api.room.create_room(
                api.CreateRoomRequest(name=room_name)
            )
            print(f"✅ Room created: {room_name}")
        except Exception as e:
            print(f"ℹ️  Room already exists: {room_name}")
        
        # Step 2: Try to dispatch agent (optional, agents can auto-join)
        try:
            # Try the dispatch method
            job = await livekit_api.agent_dispatch.create_dispatch(
                api.CreateAgentDispatchRequest(room=room_name)
            )
            print(f"✅ Agent dispatched! Job ID: {job.agent_id}")
        except AttributeError:
            # If agent dispatch not available, agent will auto-join when participant joins
            print(f"ℹ️  Agent dispatch not available, agent will auto-join room")
        except Exception as e:
            print(f"ℹ️  Agent dispatch info: {e}")
        
        # Step 3: Generate access token for participant
        token = api.AccessToken(
            os.getenv("LIVEKIT_API_KEY"),
            os.getenv("LIVEKIT_API_SECRET")
        )
        
        token.with_identity(participant_name).with_name(participant_name)
        token.with_grants(
            api.VideoGrants(
                room_join=True,
                room=room_name,
                can_publish=True,
                can_subscribe=True,
            )
        )
        
        access_token = token.to_jwt()
        
        return {
            "success": True,
            "token": access_token,
            "room_name": room_name,
            "livekit_url": os.getenv("LIVEKIT_URL"),
            "message": "Connected! Agent will join automatically."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Always close the API connection
        await livekit_api.aclose()


@app.get("/rooms")
async def list_rooms():
    """List all active rooms"""
    # Create API instance inside the async function
    livekit_api = get_livekit_api()
    
    try:
        rooms = await livekit_api.room.list_rooms(api.ListRoomsRequest())
        return {
            "success": True,
            "rooms": [
                {
                    "name": room.name,
                    "num_participants": room.num_participants,
                    "creation_time": room.creation_time,
                }
                for room in rooms
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Always close the API connection
        await livekit_api.aclose()


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting LiveKit Voice Agent API Server...")
    print(f"📍 API will be available at: http://localhost:8000")
    print(f"📖 API docs at: http://localhost:8000/docs")
    print(f"⚠️  Keep this terminal running!")
    
    # Run with proper configuration
    uvicorn.run(
        app, 
        host="0.0.0.0", 
        port=8000,
        log_level="info",
        access_log=True
    )