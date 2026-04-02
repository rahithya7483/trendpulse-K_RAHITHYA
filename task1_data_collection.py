import requests
import time
import os
import re
import json
from datetime import datetime

stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
item_url = "https://hacker-news.firebaseio.com/v0/item/{}.json"

headers = {
    "User-Agent": "TrendPulse/1.0"
    }

categories = {
    "technology": ["ai", "software", "tech", "code", "computer", "data", "cloud", "api", "gpu", "llm"],
    "worldnews": ["war", "government", "country", "president", "election", "climate", "attack", "global"],
    "sports": ["nfl", "nba", "fifa", "sport", "game", "team", "player", "league", "championship"],
    "science": ["research", "study", "space", "physics", "biology", "discovery", "nasa", "genome"],
    "entertainment": ["movie", "film", "music", "netflix", "game", "book", "show", "award", "streaming"]
}

def cate_title(title):
    t_low = title.lower()
    for cat,keys in categories.items():
        for k in keys:
            pat = r"\b" + re.escape(k) + r"\b"
            if re.search(pat,t_low):
                return cat
    return None

try:
    res = requests.get(stories_url, headers = headers)
    res.raise_for_status()
    ids = res.json()[:500]
except Exception as e:
    print("Failed to fetch top stories: ",e)
    exit()

data = {cat: [] for cat in categories.keys()}

for id_ in ids:
    try:
        res = requests.get(item_url.format(id_), headers=headers)
        res.raise_for_status()
        story = res.json()

        if not story or 'title' not in story:
            continue
        category = cate_title(story['title'])
        if category is None:
            continue
        if len(data[category]) >= 25:
            continue
        dt = {
            "post_id": story.get("id"),
            "title": story.get("title"),
            "category": category,
            "score": story.get("score", 0),
            "num_comments": story.get("descendants", 0),
            "author": story.get("by"),
            "collected_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        data[category].append(dt)

        if all(len(data[cat]) >= 25 for cat in categories):
            break
    except Exception as e:
        print(f"Failed to fetch story {id_}: {e}")
        continue

final_data = []
for cat in categories:
    final_data.extend(data[cat])
    time.sleep(2)

if not os.path.exists("data"):
    os.makedirs("data")

file = f"data/trends_{datetime.now().strftime('%Y%m%d')}.json"
with open(file, 'w', encoding = 'utf-8') as f:
    json.dump(final_data, f, indent = 4)

print(f"Collected {len(final_data)} stories. Saved to {file}")
