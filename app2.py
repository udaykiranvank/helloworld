import json
from youtube_transcript_api import YouTubeTranscriptApi
import re
ytt_api = YouTubeTranscriptApi()
transcript = ytt_api.fetch("GqbLovThG0I")

def clean_text(text):
    text = re.sub(r"\[.*?\]", "", text)   # remove [Music], [Applause]
    text = re.sub(r"\s+", " ", text)
    return text.strip()

data = []
for entry in transcript:
    data.append({
        "start": entry.start,
        "duration": entry.duration,
        "text": clean_text(entry.text)
    })

with open("transcript.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("Transcript saved to transcript.json")
