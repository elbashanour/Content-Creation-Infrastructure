# Content Creation Infrastructure

[العربية](README.md) · **English**

Every free tool you need to produce a complete video: from the idea, to the script, to the voiceover, to the images, to the final cut. Every tool here is open source, its license allows personal and commercial use, and there is no subscription, no price and no paid service.

The idea is simple: instead of paying five different services every month, everything runs on your own machine, and the only cost is your machine's time.

## What's in the repo

```
Content-Creation-Infrastructure/
├── Scripts/            Stage 1: research and writing the script
├── Audio/              Stages 2 and 3: text to speech, and audio to text
├── Visuals/            Stage 4: images, backgrounds and preparation
├── Video_Automation/   Stage 5: assembling the video, subtitles and automated editing
├── pipeline.sh         One script that runs every stage in order
└── config.example.env  Project settings (copy it to .env)
```

Each folder has a short `README.md` explaining its tools, a `requirements.txt`, and ready-to-run templates.

## Before you start: setting up the machine

The basics (once only):

1. **Python 3.12 or newer**
   - Windows: `winget install Python.Python.3.12`
   - or from https://www.python.org/downloads/
   - Important: tick "Add Python to PATH" during installation.

2. **FFmpeg** (the engine that reads and writes every audio and video file)
   - Windows: `winget install Gyan.FFmpeg`
   - or from https://www.gyan.dev/ffmpeg/builds/ (download `ffmpeg-release-essentials.zip`, unzip it and add its `bin` folder to PATH)
   - To check: `ffmpeg -version`

3. **Ollama** (runs language models on your machine, free and offline)
   - from https://ollama.com/download
   - After installing: `ollama pull qwen2.5:7b`
   - To check: `ollama list`

4. **Git** (to download the tools and keep them updated)
   - `winget install Git.Git`

Then, for each folder you work in:

```bash
cd Scripts
python -m venv .venv
.venv\Scripts\activate      # on Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## The pipeline: how the tools fit together

```
    idea  →  research  →  script  →  voiceover  →  timed subtitles  →  images  →  video
     (1)       (2)         (3)         (4)              (5)              (6)       (7)
```

1. **Idea and script**: you write what you want to say, and the tool helps you shape it into an intro, a body and a close.
2. **Research**: pull the text out of articles and files and clean it, so the model works on real information rather than guesses.
3. **Voiceover**: the text becomes a synthetic human voice, generated locally.
4. **Transcription and timing**: the audio comes back as text, this time with a timestamp for every word, and that is what builds the subtitles.
5. **Images**: background images or explanatory graphics, with background removal and size preparation.
6. **Assembly**: images, audio and subtitles become a single video file.

## The tools: what each one does, and its license

### 1) Scripts: the idea, research and writing

| Tool | What it does | License | Link |
|---|---|---|---|
| Ollama | Runs language models on your machine, offline and free | MIT | https://github.com/ollama/ollama |
| Fabric | Ready-made prompt patterns (summaries, idea extraction, rewriting) from the terminal | MIT | https://github.com/danielmiessler/fabric |
| Trafilatura | Pulls the clean article text out of any link, with no ads or menus | Apache-2.0 | https://github.com/adbar/trafilatura |
| MarkItDown | Converts PDF, Word and PowerPoint into Markdown a model can read | MIT | https://github.com/microsoft/markitdown |
| SearXNG | A meta search engine you run yourself, so you need no API keys | AGPL-3.0 | https://github.com/searxng/searxng |
| LanguageTool | Spelling and grammar check for the script before you record | LGPL-2.1 | https://github.com/languagetool-org/languagetool |

### 2) Audio: voice and speech

| Tool | What it does | License | Link |
|---|---|---|---|
| Piper | Fast, light text to speech that runs on an ordinary CPU | GPL-3.0 | https://github.com/OHF-Voice/piper1-gpl |
| Chatterbox | Text to speech with more expression (emotion, pauses, emphasis) | MIT | https://github.com/resemble-ai/chatterbox |
| Coqui TTS (maintained fork) | Multilingual voices, and voice cloning from a short sample | MPL-2.0 | https://github.com/idiap/coqui-ai-TTS |
| faster-whisper | Fast CPU transcription, an optimised build of Whisper | MIT | https://github.com/SYSTRAN/faster-whisper |
| whisper.cpp | The same Whisper without Python, for long audio files | MIT | https://github.com/ggml-org/whisper.cpp |
| WhisperX | Transcription with a timestamp per word, the basis for subtitles | BSD-2-Clause | https://github.com/m-bain/whisperX |
| Silero VAD | Tells speech apart from silence, for splitting and cleaning audio | MIT | https://github.com/snakers4/silero-vad |
| DeepFilterNet | Removes background noise from a recording (fan, street, echo) | MIT / Apache-2.0 | https://github.com/Rikorose/DeepFilterNet |
| Audacity | Manual audio cleanup for when you need to work by ear | GPL-2.0 | https://github.com/audacity/audacity |

### 3) Visuals: images

| Tool | What it does | License | Link |
|---|---|---|---|
| ComfyUI | Image generation on your machine as a visual chain of steps (needs a graphics card) | GPL-3.0 | https://github.com/Comfy-Org/ComfyUI |
| Stable Diffusion WebUI | A simpler interface for generating images locally | AGPL-3.0 | https://github.com/AUTOMATIC1111/stable-diffusion-webui |
| FLUX.1-schnell | An open-weights image model whose license allows commercial use | Apache-2.0 | https://github.com/black-forest-labs/flux |
| rembg | Removes image backgrounds in batches | MIT | https://github.com/danielgatis/rembg |
| Pillow | Crop, resize, upscale, write on images, and set exact sizes | MIT-CMU | https://github.com/python-pillow/Pillow |
| ImageMagick | Fast commands to convert and combine hundreds of images | ImageMagick License | https://github.com/ImageMagick/ImageMagick |
| chaiNNer | Upscales and improves older images as a chain of steps | GPL-3.0 | https://github.com/chaiNNer-org/chaiNNer |

### 4) Video_Automation: video and subtitles

| Tool | What it does | License | Link |
|---|---|---|---|
| FFmpeg | The core engine: cut, merge, compress, burn subtitles, normalise audio | LGPL-2.1+ / GPL-2.0+ | https://github.com/FFmpeg/FFmpeg |
| MoviePy | Editing in code: images, audio and effects, without opening an app | MIT | https://github.com/Zulko/moviepy |
| pysubs2 | Reads and writes SRT and ASS subtitle files and shifts their timing | MIT | https://github.com/tkarabela/pysubs2 |
| auto-editor | Cuts silence and dead time out of a video automatically | Unlicense | https://github.com/WyattBlue/auto-editor |
| Manim | Animated explanatory graphics (numbers, equations, diagrams) in code | MIT | https://github.com/ManimCommunity/manim |
| OBS Studio | Screen and camera recording for when you film yourself | GPL-2.0 | https://github.com/obsproject/obs-studio |

## Running a whole project: a 60-second video

Every command below is already written inside the files themselves. All you do is edit the paths.

```bash
# 1) Settings, once
cp config.example.env .env

# 2) Research: turn links or PDFs into clean text
python Scripts/01_collect_sources.py --urls "https://example.com/article" --out data/research

# 3) Ideas and an outline
python Scripts/02_idea_and_outline.py --notes data/research --topic "your video topic" --out data/outline.md

# 4) The full script
python Scripts/03_write_script.py --outline data/outline.md --seconds 60 --out data/script.txt

# 5) Language check (optional)
python Scripts/04_check_script.py --file data/script.txt

# 6) Voiceover
python Audio/01_tts_piper.py --script data/script.txt --out data/voice.wav

# 7) Clean and level the audio
bash Audio/03_clean_audio.sh data/voice.wav data/voice_clean.wav

# 8) Timed subtitles from the audio itself (more accurate than estimated timing)
python Audio/02_transcribe_whisper.py --audio data/voice_clean.wav --out data/subs.srt

# 9) Images: prepare the video's dimensions
python Visuals/03_prepare_slides.py --images data/images --out data/slides --size 1080x1920

# 10) The video
python Video_Automation/01_build_video.py --images data/slides --audio data/voice_clean.wav --out data/draft.mp4
bash Video_Automation/02_burn_subtitles.sh data/draft.mp4 data/subs.srt data/final.mp4
```

Or all of it in one go: `bash pipeline.sh`, after editing the variables at the top of it.

## Hardware notes

A machine with no graphics card (8 GB of RAM, an older CPU) runs these without trouble:

- Ollama with a small model such as `qwen2.5:3b` or `llama3.2:3b` (7b works but slower; expect a minute or two per reply)
- Piper for the voiceover (very fast on a CPU)
- faster-whisper with the `small` or `base` model (the `large` model will not keep up)
- FFmpeg, MoviePy, Pillow, rembg and auto-editor

**Generating images locally (ComfyUI / Stable Diffusion / FLUX)** needs a graphics card with at least 6 GB of VRAM. Without one it is extremely slow (minutes per image) or it stops. The practical answer: use images from free licensed libraries, or run generation on a machine with a graphics card when you have one. The templates are ready, they just need the hardware.

## Repo rules

- **Everything is free and open source**: no tool here is paid or a limited trial. All the licenses above allow commercial use, with one exception: GPL and AGPL require that if you modify the tool itself and distribute it, you distribute your changes under the same license. Using a tool in your own work does not oblige you to publish anything.
- **No secrets in the repo**: keys and passwords go in `.env` only, and that file is excluded in `.gitignore`.
- **Economical**: every template runs locally. No command spends credits or calls a paid API. Models download once and then work forever.
- **Safe**: no script here does anything odd to your machine. Every file is written so you can read it before you run it.

### Model licenses (a different thing from tool licenses)

The tools themselves are open source as listed above. But the **weights** that run inside them have their own licenses, which is worth knowing if you publish commercial content:

- Whisper (the transcription models): MIT, commercial use is free.
- Piper (the voiceover voices): the license of each voice is set on its own HuggingFace page, and most are free for commercial use.
- FLUX.1-schnell: Apache-2.0, commercial use allowed.
- Stable Diffusion 1.5: the CreativeML OpenRAIL-M license, which allows commercial use with restrictions on harmful uses.
- Kokoro and Chatterbox: Apache-2.0 and MIT.

The practical rule: before you publish commercial content, open the page of the model you used and read its license. The only thing that changes from one model to another is the weights, not the tools.

## If something doesn't work

- `ffmpeg not found`: it is not on PATH, or you need to close the terminal and open it again.
- `ollama: connection refused`: the Ollama service is not running; start it from the Start menu.
- The model is very slow: try a smaller one (`qwen2.5:3b`), and lower `OLLAMA_NUM_CTX`.
- Subtitles drift away from the audio: try a slightly larger Whisper model (`small` instead of `base`), and make sure the audio is clean.

## License

MIT. See [LICENSE](LICENSE).
