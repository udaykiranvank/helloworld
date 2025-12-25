from youtube_transcript_api import YouTubeTranscriptApi
ytt_api = YouTubeTranscriptApi()
transcript=ytt_api.fetch("GqbLovThG0I")
with open("transcript.txt", "w", encoding="utf-8") as f:
    for entry in transcript:
        f.write(entry.text + "\n")

print("Transcript saved to transcript.txt")

