import re
import uuid
import os
import json
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part

load_dotenv()

post_generator_agent = Agent(
    name="post_generator_agent",
    model="gemini-2.0-flash",
    description="An agent that generates detailed post content based on a weekly strategy.",
    instruction=(
        "You are a creative social media content writer. Given a 5-day content strategy, generate one detailed post for each day. "
        "Each post should include:\n"
        "- day number\n"
        "- platform\n"
        "- caption (engaging and relevant to the theme)\n"
        "- hashtags\n"
        "- visual_prompt (a short description for an image or video the design team or AI image tool can use)\n"
        "Respond ONLY with a valid JSON array. Do not include any extra explanation, heading, or markdown."
    )
)

runner = InMemoryRunner(agent=post_generator_agent)
def extract_json_array(text: str):
    """
    Extracts the first JSON array from a text blob using regex.
    """
    match = re.search(r"\[\s*{.*?}\s*]", text, re.DOTALL)
    if match:
        return json.loads(match.group())
    else:
        raise ValueError("No valid JSON array found in the response.")

async def generate_posts_from_strategy(strategy_json):
    input_text = (
        "Here is the 5-day strategy to convert into daily social media posts:\n\n"
        + json.dumps(strategy_json, indent=2)
        + "\n\nGenerate one post per day as described."
    )

    content = Content(role="user", parts=[Part(text=input_text)])
    user_id = "test-user"
    session_id = str(uuid.uuid4())

    await runner.session_service.create_session(
        app_name=runner.app_name,
        user_id=user_id,
        session_id=session_id,
    )

    response = ""
    async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if hasattr(part, "text"):
                    response += part.text

    print(response)
    # Extract JSON block from response
    try:
        posts_data = extract_json_array(response)
    except Exception as e:
        raise ValueError("Failed to extract valid JSON from the post generator response.") from e

    os.makedirs("data", exist_ok=True)
    with open("data/posts_output.json", "w") as f:
        json.dump(posts_data, f, indent=2)

    return posts_data
