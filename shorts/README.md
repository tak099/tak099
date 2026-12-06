# The Free AI Desk: Shorts builder

Builds finished YouTube Shorts (1080 x 1920, 30 fps) for $0: kinetic infographic animation, AI voiceover and original music in one MP4.

## How it works

1. **Animation:** each Short is one `scene.html` file. Every frame is drawn from a timeline, then Playwright captures each frame and ffmpeg encodes the video.
2. **Voice:** the Kokoro open-source voice model (Apache 2.0, commercial use allowed) reads each caption line on its exact cue. The default voice is `af_heart`.
3. **Music:** an original track composed in code, with no samples and no licences needed. The music drops lower whenever the voice speaks.

## First-time setup

```bash
./setup.sh
```

## Build a Short

```bash
./build.sh short1 dark hiphop
./build.sh short2 dark synthpop
```

| Option | Choices |
| --- | --- |
| Theme | `dark` (channel default), `light`, `pop` |
| Mood | `lofi`, `electro`, `piano`, `marimba`, `guitar`, `hiphop`, `ambient`, `synthpop` |
| Voice | `af_heart` (channel voice), `am_michael`, `am_puck`, `am_fenrir` |

Videos land in `output/`.

## Visual styles

| Style | Template | Best for |
| --- | --- | --- |
| Kinetic infographic | `videos/short2/scene.html` | Tool lists, comparisons, tips |
| Graph | `videos/short4/scene.html` | Step-by-step workflows |

## Music by content pillar

| Pillar | Mood |
| --- | --- |
| Free tools | `hiphop` (signature sound) |
| Versus | `synthpop` |
| Prompt tips | `lofi` |
| Work smarter | `guitar` |
| AI news | `electro` |

## Make a new Short

1. Copy `videos/short2` to `videos/short3`.
2. Edit the `phrases` list: each line is `[start, end, "caption text"]`. Use `*word` for bold and `^word` for the pink highlight.
3. Edit the `CH` and `CHL` lists for the chapter pills.
4. Replace the scene functions with new drawings. Use new layouts each time, because YouTube refuses ads on near-identical template videos.
5. Run `./build.sh short3 dark lofi`.

## Automation (Phase 1)

A scheduled task runs `automation/PLAYBOOK.md` 3 times a week: research, hook bank, strategy, script, fact check, video, frame check, cover and caption, then a phone notification for approval.

| File | Job |
| --- | --- |
| `automation/research.py` | Finds outlier Shorts with the YouTube Data API |
| `automation/qa.py` | Automatic checks, contact sheet and cover frame |
| `data/content-map.json` | Every Short made, by pillar, plus topic ideas |
| `data/hook-bank.md` | Winning hook patterns |
| `data/lessons.md` | What works for this channel (Phase 3) |

## Folder map

```
shorts/
  build.sh, setup.sh
  engine/   render.js, voice.py, music.py, models/ (downloaded by setup.sh, not committed)
  videos/   short1/, short2/ with scene.html and voice-script.txt
  output/   finished MP4s
  automation/, data/, runs/   the daily pipeline and its memory
```
