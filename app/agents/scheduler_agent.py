import json
import re
import uuid
from datetime import datetime
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part

scheduler_agent = Agent(
    name="scheduler_agent",
    model="gemini-2.0-flash",
    description="Schedules posts for the best time based on platform and weekly plan.",
    instruction=(
        "You are a scheduling assistant. Given a list of social media posts and a starting Monday date, "
        "assign each post a specific date and time based on best practices for the platform.\n"
        "Each output item should contain:\n"
        "- title: A short title for the post\n"
        "- platform\n"
        "- start_datetime (ISO 8601)\n"
        "- end_datetime (30 minutes later)\n"
        "- caption\n"
        "- media_prompt\n"
        "- media_url: null\n"
        "- post_metadata: object with hashtags (array), post_type (optional), location (optional), alt_text (optional), tagged_accounts (optional)\n\n"
        "Use the provided start date as the Monday reference. Use best times for each platform:\n"
        "- Instagram: 11:00 AM\n"
        "- Facebook: 1:00 PM\n"
        "- TikTok: 6:00 PM\n"
        "- LinkedIn: 9:00 AM\n"
        "- Twitter: 12:00 PM\n"
        "Ensure dates move sequentially from the given Monday for each post."
        "You must respond with only a valid JSON array and no explanation, formatting, or code block syntax."
    )
)

def extract_json_from_response(response: str):
    # This regex extracts the content between triple backticks, if any
    match = re.search(r"```(?:\w+)?\s*([\s\S]*?)\s*```", response)
    cleaned = match.group(1) if match else response.strip()
    return json.loads(cleaned)

runner = InMemoryRunner(agent=scheduler_agent)

async def schedule_posts(posts_data, start_monday_date, time_zone):
    """
    posts_data: List of dicts from post_generator_agent
    start_monday_date: Date string (YYYY-MM-DD) of the upcoming Monday
    time_zone: e.g. 'Africa/Johannesburg'
    """
    input_text = json.dumps({
        "time_zone": time_zone,
        "start_monday_date": start_monday_date,
        "posts": posts_data
    }, indent=2)

    content = Content(role="user", parts=[Part(text=input_text)])
    user_id = "test-user"
    session_id = str(uuid.uuid4())
    response = ""

    # Create session before running
    await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=user_id,
        session_id=session_id,
    )

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text"):
                    response += part.text


    try:
        scheduled_data = extract_json_from_response(response)
    except Exception as e:
        raise ValueError("Failed to parse scheduler response.") from e

    with open("data/scheduled_posts.json", "w") as f:
        json.dump(scheduled_data, f, indent=2)

    return scheduled_data
