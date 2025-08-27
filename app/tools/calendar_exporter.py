# tools/calendar_exporter.py

from ics import Calendar, Event

def create_ics_file(posts_data: list, output_file: str = "data/scheduled_posts.ics"):
    calendar = Calendar()

    for post in posts_data:
        event = Event()
        event.name = post["title"]
        event.begin = post["start_datetime"]
        event.end = post["end_datetime"]
        description = post["caption"]
        if post.get("media_prompt"):
            description += f"\n\nMedia Prompt: {post['media_prompt']}"
        if post.get("post_metadata", {}).get("hashtags"):
            description += f"\n\nHashtags: {' '.join(post['post_metadata']['hashtags'])}"
        event.description = description
        calendar.events.add(event)

    with open(output_file, "w") as f:
        f.writelines(calendar)
    print(f"✅ ICS file created at: {output_file}")
