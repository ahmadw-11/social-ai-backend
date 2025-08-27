# tools/post_to_facebook.py

import json
import requests
from datetime import datetime, timezone
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

PAGE_ACCESS_TOKEN = os.getenv("FB_PAGE_ACCESS_TOKEN")
PAGE_ID = os.getenv("FB_PAGE_ID")

def post_to_facebook(caption, image_url=None):
    """Post a message (and optionally an image) to the Facebook Page."""
    if not PAGE_ACCESS_TOKEN or not PAGE_ID:
        raise ValueError("Missing FB_PAGE_ACCESS_TOKEN or FB_PAGE_ID in environment variables.")

    if image_url:
        upload_url = f"https://graph.facebook.com/{PAGE_ID}/photos"
        payload = {
            'url': image_url,
            'caption': caption,
            'published': "false",
            'access_token': PAGE_ACCESS_TOKEN
        }
    else:
        upload_url = f"https://graph.facebook.com/{PAGE_ID}/feed"
        payload = {
            'message': caption,
            'published': "false",
            'access_token': PAGE_ACCESS_TOKEN
        }

    response = requests.post(upload_url, data=payload)
    return response.json()

def post_to_facebook_from_json_string(scheduled_posts):
    """Run post automation from a JSON string."""
    # try:
    #     scheduled_posts = json.loads(json_string)
    # except json.JSONDecodeError as e:
    #     raise ValueError("Invalid JSON input") from e

    for post in scheduled_posts:
        if post.get("platform", "").lower() != "facebook":
            continue

        # Only post if current time >= scheduled time
        now = datetime.now(timezone.utc).astimezone()
        post_time = datetime.fromisoformat(post['start_datetime'])

        if now >= post_time:
            print(f"Posting: {post['title']}")
            result = post_to_facebook(post['caption'], post.get("media_url"))
            print("Result:", result)