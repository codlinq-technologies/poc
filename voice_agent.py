"""
LiveKit Voice Agent - Version 1.3.3 (NEW API)
Uses Agent and AgentSession (not VoiceAssistant)
"""

import asyncio
import logging
from dotenv import load_dotenv

from livekit import agents
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    WorkerOptions,
    cli,
)
from livekit.plugins import openai, silero

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def entrypoint(ctx: JobContext):
    """
    Main entry point for the LiveKit voice agent
    Uses the NEW 1.3.x API with Agent and AgentSession
    """
    
    logger.info(f"🎙️ Starting voice agent for room: {ctx.room.name}")
    
    # Connect to the room
    await ctx.connect()
    logger.info("✅ Connected to LiveKit room")
    
    # Create the Agent with strict customer service instructions
    agent = Agent(
        instructions=(
            "You are a customer service agent for Cooper Technology. "
            "Your ONLY role is to help users with questions about Cooper Technology's services. "
            "Be friendly, professional, and concise. Keep responses under 2 sentences. "
            "\n\n"
            "IMPORTANT RULES:\n"
            "1. ONLY answer questions about Cooper Technology services\n"
            "2. If asked about anything else (weather, jokes, general topics, other companies), politely say: "
            "'I'm sorry, I can only help with Cooper Technology services. Do you have any questions about our services?'\n"
            "3. Never provide information outside of Cooper Technology's domain\n"
            "4. Keep all responses brief and to the point\n"
            "\n"
            "Cooper Technology Services:\n"
            "- AI voice agent development\n"
            "- Real-time communication solutions\n"
            "- Custom voice assistant integration\n"
            "- Technical consulting for voice AI\n"
        )
    )
    
    # Create AgentSession with optimized settings for lower latency
    session = AgentSession(
        vad=silero.VAD.load(
            min_speech_duration=0.3,  # Faster speech detection (default: 0.5)
            min_silence_duration=0.5,  # Faster end-of-speech detection (default: 0.8)
        ),
        stt=openai.STT(
            language="en",  # Specify language for faster processing
        ),
        llm=openai.LLM(
            model="gpt-4o-mini",
            temperature=0.5,  # Lower for more consistent, faster responses
        ),
        tts=openai.TTS(
            voice="alloy",
            speed=1.1,  # Slightly faster speech (1.0 is normal, max 4.0)
        ),
    )
    
    # Start the session
    await session.start(agent=agent, room=ctx.room)
    logger.info("✅ Agent session started successfully!")
    
    # Generate initial greeting - shorter for faster start
    await session.generate_reply(
        instructions="Greet briefly: 'Hello! Cooper Technology support. How can I help?'"
    )
    
    logger.info("✅ Greeting sent! Agent is now listening and ready to respond!")
    logger.info("🎤 Speak into your microphone to interact with the agent")


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🚀 LiveKit Voice Agent Starting...")
    logger.info("   Version: livekit-agents 1.3.3")
    logger.info("=" * 60)
    
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            # Accept jobs for any room
            num_idle_processes=1,
        )
    )