How The Free AI Desk makes Shorts with zero credits

Purpose: hand this to another chat session so it can build videos the same way.
Channel: The Free AI Desk (YouTube @TheFreeAIDesk, Instagram thefreeaidesk).
Output: vertical 1080x1920 MP4, 30 fps, 15 to 30 seconds, with voice, music and captions.

1. The short answer

Every step runs on free, open-source software inside a cloud workspace (Claude Code on the web).
No paid AI video, voice, music or image service is used to make the videos.
vidIQ credits are used only when someone chooses to, for research extras such as reading a reel's transcript.
The only real cost is Claude plan usage, because the build runs many steps.

2. The tools, by job

Voice (narration)
- Kokoro TTS, open-source text-to-speech model (kokoro-onnx Python package, model files kokoro-v1.0.int8.onnx and voices-v1.0.bin from github.com/thewh1teagle/kokoro-onnx).
- Voice: af_heart. Speed 1.05 for facts and news.
- Runs fully offline after download. No API key, no credits.

Animation (the visuals)
- Each scene is a single HTML file with inline SVG, written by Claude as code.
- The file exposes window.render(t) (draws the frame at time t) and window.DURATION.
- Characters, robots, chat bubbles, emails, stamps, cards and icons are all drawn in SVG code. No stock footage, no image generator.

Rendering (frames to video)
- Playwright with headless Chromium (pre-installed in the workspace) opens the scene and screenshots every frame.
- Node.js script engine/render.js pipes the frames into ffmpeg.
- ffmpeg (libx264, CRF 18, yuv420p) encodes the silent MP4.

Background music
- engine/music.py, a small Python music generator written for this project (numpy + soundfile).
- Makes original royalty-free beds in moods such as electro, synthpop and ambient, and ducks under the voice.
- No licensed tracks, no copyright claims.

Captions
- build_talk.py splits each line into chunks of up to 7 words, timed to the voice.
- Words marked ^ show in pink, words marked * show in bold. Rendered as HTML text inside the scene.

Mixing
- ffmpeg joins the silent video and the voice + music track (AAC 192k).

Quality check
- automation/qa.py (Python + ffmpeg/ffprobe) runs 7 checks: size 1080x1920, length 15 to 59 s, has audio, loudness -30 to -12 dB, no clipping, no black gaps, no frozen picture over 3 s. It also saves a contact sheet and cover frame.

Thumbnails
- An HTML page in brand colours, screenshotted at 1080x1920 with Playwright. Free.

Checking frames before the full render
- A Playwright snapshot script grabs a few frames. Pillow (PIL) stitches them into one contact sheet for review.

Research and fact checks
- YouTube Data API v3 (free Google API key, stored as a secure network secret, never pasted in chat) to find trending Shorts and views-to-subscribers ratios.
- Web search to verify every claim against official or primary sources (system cards, company reports, major news outlets).

Storage and history
- Git and GitHub (repository tak099/tak099). Every video, script and posting kit is committed.

Posting
- Done by hand on the phone at 7 PM Riyadh time. Free native scheduling: YouTube Studio Schedule and Instagram "Schedule this post".

3. Folder layout (inside shorts/)

- engine/render.js: renders a scene to MP4.
- engine/music.py: generates the music bed.
- engine/models/: Kokoro voice model files.
- videos/<name>/ep.json: the script, one entry per line (id, say, caption).
- videos/<name>/build_talk.py: makes voice.wav and data.js (line timings, captions, total length).
- videos/<name>/scene.html: the animated scene.
- videos/<name>/thumbnail-1080x1920.jpg: the thumbnail.
- output/: finished MP4s.
- automation/qa.py: quality check.
- launch/posts/post-<name>.md: fact check, YouTube and Instagram details.
- data/content-map.json: list of every video and its status.
- setup.sh: one-time install of Kokoro and its model.

4. The build steps for one video

1. Pick a topic and verify every fact against primary sources.
2. Write ep.json: hook (payoff in the first second), story lines, a yes/no or "cute or scary" question at the end.
3. python3 build_talk.py ep.json data.js voice.wav
4. Write scene.html (copy the head of an earlier scene for styles and helpers, then write a new render function).
5. Snapshot a few frames and review them. Fix overlaps and small text.
6. node engine/render.js videos/<name>/scene.html dark /tmp/v.mp4
7. python3 engine/music.py videos/<name>/voice.wav /tmp/mix.wav <seconds> <mood> <seed>
8. ffmpeg -y -i /tmp/v.mp4 -i /tmp/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest output/<name>.mp4
9. python3 automation/qa.py output/<name>.mp4 /tmp/qa (all 7 checks must pass)
10. Make the thumbnail, write the posting kit, commit and push.

5. Rules we follow

- Never invent AI answers, quotes or numbers. Label drawings as illustrations.
- Credit sources on screen.
- Never copy another creator's video, audio, images or script. Format ideas only.
- No real person's face or voice. No voice cloning.
- Short and punchy: 15 to 25 seconds, payoff in the first second, bigger captions.
- Never post without the owner's approval.

6. Where credits could be spent (only with the owner's yes)

- vidIQ: transcripts (5 credits), reel analysis (10), AI images (12 each), AI voice or music (25 to 28). None are needed for the normal build.
