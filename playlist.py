import yt_dlp

def extract_and_save_playlist_links(playlist_url, output_file="playlist_links.txt"):
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,
        'skip_download': True
    }

    video_links = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)

        for entry in info.get('entries', []):
            if entry and 'id' in entry:
                link = f"https://www.youtube.com/watch?v={entry['id']}"
                video_links.append(link)

    # Save to text file
    with open(output_file, "w", encoding="utf-8") as f:
        for link in video_links:
            f.write(link + "\n")

    return len(video_links)


if __name__ == "__main__":
    playlist_url = input("Enter YouTube playlist URL: ")
    count = extract_and_save_playlist_links(playlist_url)

    print(f"\n✅ Done! {count} video links saved to 'playlist_links.txt'")
