import json
import numpy as np
import re
from sentence_transformers import SentenceTransformer
from numpy.linalg import norm


# -------------------------
# Utility functions
# -------------------------

def cosine_similarity(a, b):
    return np.dot(a, b) / (norm(a) * norm(b))


def contains_cue_phrase(sentence: str) -> bool:
    cue_phrases = [
        "now let",
        "moving on",
        "let us",
        "next",
        "the next",
        "coming to",
        "let's talk",
        "the question is"
    ]
    s = sentence.lower()
    return any(phrase in s for phrase in cue_phrases)


# -------------------------
# Core segmentation logic
# -------------------------

def semantic_segmentation(
    video_knowledge_path: str,
    window_size: int = 6,
    similarity_threshold: float = 0.65,
    sustain_windows: int = 2
):
    """
    Conservative semantic segmentation:
    - Sliding embedding window
    - Cosine similarity drift
    - Sustained drop detection
    """

    with open(video_knowledge_path, "r", encoding="utf-8") as f:
        knowledge = json.load(f)

    base_segment = knowledge["segments"][0]
    sentences = normalize_sentences(base_segment["sentences"])

    print(f"🔹 Total sentences: {len(sentences)}")

    # Load embedding model
    model = SentenceTransformer("all-MiniLM-L6-v2")

    # Sentence embeddings
    sentence_embeddings = model.encode(sentences, show_progress_bar=True)

    # Build sliding windows
    windows = []
    window_sentence_indices = []

    for i in range(len(sentences) - window_size + 1):
        window_emb = np.mean(sentence_embeddings[i:i + window_size], axis=0)
        windows.append(window_emb)
        window_sentence_indices.append((i, i + window_size))

    # Detect semantic drift
    boundaries = []
    drop_count = 0

    for i in range(len(windows) - 1):
        sim = cosine_similarity(windows[i], windows[i + 1])

        # Check cue phrase inside the boundary region
        cue_boost = any(
            contains_cue_phrase(sentences[j])
            for j in range(*window_sentence_indices[i + 1])
        )

        effective_threshold = similarity_threshold + 0.05 if cue_boost else similarity_threshold

        if sim < effective_threshold:
            drop_count += 1
        else:
            drop_count = 0

        if drop_count >= sustain_windows:
            boundary_sentence_index = window_sentence_indices[i + 1][0]
            boundaries.append(boundary_sentence_index)
            drop_count = 0

    # Always include start and end
    boundaries = sorted(set([0] + boundaries + [len(sentences)]))

    # -------------------------
    # Build new segments
    # -------------------------

    new_segments = []
    segment_id = 1

    for i in range(len(boundaries) - 1):
        start_idx = boundaries[i]
        end_idx = boundaries[i + 1]

        seg_sentences = sentences[start_idx:end_idx]
        if not seg_sentences:
            continue

        seg_text = " ".join(seg_sentences)

        new_segments.append({
            "segment_id": f"S{segment_id}",
            "start": base_segment["start"],   # refined later
            "end": base_segment["end"],       # refined later
            "text": seg_text,
            "sentences": seg_sentences,
            "summary": "",
            "concept_ids": []
        })

        segment_id += 1
        print(f"Window {i} → {i+1} | similarity = {sim:.3f}")


    # Replace segments in knowledge
    knowledge["segments"] = new_segments

    # Save back
    with open(video_knowledge_path, "w", encoding="utf-8") as f:
        json.dump(knowledge, f, ensure_ascii=False, indent=2)

    print(f"✅ Semantic segmentation complete")
    print(f"📊 Total segments created: {len(new_segments)}")


# -------------------------
# Run
# -------------------------
def normalize_sentences(sentences, max_words=20):
    normalized = []
    for s in sentences:
        words = s.split()
        if len(words) <= max_words:
            normalized.append(s)
        else:
            for i in range(0, len(words), max_words):
                chunk = " ".join(words[i:i + max_words])
                normalized.append(chunk)
    return normalized


if __name__ == "__main__":
    semantic_segmentation(
        video_knowledge_path="data/BDqvzFY72mg/video_knowledge.json",
        window_size=6,
        similarity_threshold=0.72,
        sustain_windows=1
    )
