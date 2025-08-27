import re
import uuid
import os
import json
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.runners import InMemoryRunner
from google.genai.types import Content, Part

load_dotenv()

strategy_agent = Agent(
    name="strategy_agent",
    model="gemini-2.0-flash",
    description="An agent that creates weekly social media strategies for brands.",
    instruction=(
        "You are an experienced social media strategist. "
        "Given a goal, brand, and audience, generate a detailed 5-day content strategy "
        "including the following fields for each day:\n"
        "- Platform\n"
        "- Content type (e.g., image, video, carousel)\n"
        "- Post theme\n"
        "- Objective (e.g., engagement, brand awareness, conversions)\n"
        "- Details (short description of the post and its purpose)\n\n"
        "Also, include an 'overall_guidelines' section that highlights:\n"
        "- hashtag_focus (a list of suggested hashtags),\n"
        "- visual_consistency (true/false),\n"
        "- community_engagement (true/false),\n"
        "- analytics_tracking (true/false),\n"
        "- paid_promotion (true/false).\n\n"
        "Your response MUST have two clearly separated parts:\n"
        "1. A human-readable explanation (formatted and styled for brand teams).\n"
        "2. A new line that says exactly this (case-sensitive):\n"
        "**JSON Output:**\n"
        "Then immediately below it, provide the strategy as a fully valid JSON object with the following structure:\n\n"
        "{\n"
        "  \"goal\": \"...\",\n"
        "  \"brand\": \"...\",\n"
        "  \"audience\": \"...\",\n"
        "  \"strategy\": [ ... ],\n"
        "  \"overall_guidelines\": { ... }\n"
        "}\n\n"
        "✅ Make sure the JSON is complete and doesn't contain markdown or text formatting.\n"
        "✅ Don't include extra explanation after the JSON. Just end the message after the JSON."
    )

)

runner = InMemoryRunner(agent=strategy_agent)

async def generate_strategy_async(goal, brand, audience):
    input_text = (
        f"You are a social media strategist. Based on the following inputs:\n"
        f"- Goal: {goal}\n"
        f"- Brand: {brand}\n"
        f"- Audience: {audience}\n\n"
        "Generate a detailed 5-day social media content strategy. For each day, specify:\n"
        "- Platform\n"
        "- Content type (e.g., image, video, carousel)\n"
        "- Post theme\n"
        "- Objective (e.g., engagement, brand awareness, conversions)\n\n"
        "Output the plan in a clear and structured format."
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
    # Extract parts
    # Use marker to split human-readable and JSON parts
    json_marker = "**JSON Output:**"
    if json_marker not in response:
        raise ValueError("Response does not contain '**JSON Output:**' marker.")

    human_part, rest = response.split(json_marker, maxsplit=1)
    human_part = human_part.strip()

    # Extract JSON block inside code block
    json_block_match = re.search(r"```json\s*(\{[\s\S]+?\})\s*```", rest)
    if not json_block_match:
        raise ValueError("Failed to extract valid JSON block from the response.")

    json_raw = json_block_match.group(1)

    # Try loading JSON
    try:
        json_data = json.loads(json_raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"JSON decode error: {e.msg}")

    # Optional: validate keys
    required_keys = {"goal", "brand", "audience", "strategy", "overall_guidelines"}
    if not required_keys.issubset(json_data):
        raise ValueError("Parsed JSON is missing one or more required fields.")

    # Save both outputs
    os.makedirs("data", exist_ok=True)
    with open("data/strategy_human.txt", "w", encoding="utf-8") as f:
        f.write(human_part)

    with open("data/strategy.json", "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2)

    return human_part  # You can return full response if needed
