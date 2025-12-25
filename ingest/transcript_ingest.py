import json
import os
import re
import nltk
from youtube_transcript_api import YouTubeTranscriptApi

for resource in ("punkt", "punkt_tab"):
    try:
        nltk.data.find(f"tokenizers/{resource}")
    except LookupError:
        nltk.download(resource)


def clean_text(text: str) -> str:
    text = re.sub(r"\[.*?\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def ingest_transcript(video_id: str):
    api = YouTubeTranscriptApi()
    transcript = api.fetch(video_id)

    raw_entries = []
    full_text = []
    sentences = []

    for entry in transcript:
        cleaned = clean_text(entry.text)
        if not cleaned:
            continue

        raw_entries.append({
            "start": entry.start,
            "duration": entry.duration,
            "text": cleaned
        })

        full_text.append(cleaned)
        sentences.extend(nltk.sent_tokenize(cleaned))

    video_dir = f"data/{video_id}"
    os.makedirs(video_dir, exist_ok=True)

    # Save raw transcript
    with open(f"{video_dir}/raw_transcript.json", "w", encoding="utf-8") as f:
        json.dump(raw_entries, f, ensure_ascii=False, indent=2)

    # Create canonical knowledge file
    knowledge = {
        "video_id": video_id,
        "video_title": "",
        "metadata": {
            "duration": raw_entries[-1]["start"] + raw_entries[-1]["duration"],
            "language": "en",
            "type": "lecture"
        },
        "segments": [
            {
                "segment_id": "S1",
                "start": raw_entries[0]["start"],
                "end": raw_entries[-1]["start"] + raw_entries[-1]["duration"],
                "text": " ".join(full_text),
                "sentences": sentences,
                "summary": "",
                "concept_ids": []
            }
        ],
        "concepts": [],
        "relations": [],
        "timeline": []
    }

    with open(f"{video_dir}/video_knowledge.json", "w", encoding="utf-8") as f:
        json.dump(knowledge, f, ensure_ascii=False, indent=2)

    print(f"✅ Ingestion completed for video: {video_id}")


if __name__ == "__main__":
    ingest_transcript("BDqvzFY72mg")
