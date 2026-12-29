# Strange Block Tales: shared contract

Pipeline: story.json -> voice (voice.wav + timeline.json) -> engine (video.mp4, silent) -> build (final.mp4) -> upload.
Runs unattended in a Linux container: 4 CPU (2 here), no GPU, Python 3.13, node 22, ffmpeg, /usr/bin/google-chrome.
Each folder has one owner. Never edit another folder, this file or fixtures/. Generated files go in out/<story id>/.
Every command exits non-zero with a clear one-line error on failure. Never print or store secrets.

## story.json
{
 "id": "2026-12-29-shadow-suitcase",        // date + slug, [a-z0-9-]
 "title": "...",                            // <= 80 chars, true to the video
 "description": "...", "tags": ["..."],     // no brand names, nothing misleading
 "variety": {                               // short kebab-case labels, used to keep episodes different
   "rule_family", "main_setting", "stake", "twist", "ending", "narrator_role", "tone", "structure" },
 "music": "dreamy|tense|playful|sad",
 "narrator_voice": "female|male",           // matches the narrator character
 "cast": [{ "id": "mia", "role": "narrator|other", "voice": "narrator",
            "scale": 1.0,                    // 0.7 child .. 1.15 adult
            "skin": "#f2c9a0", "hair": "short|messy|long|bun|ponytail|curly|bald|cap|beanie|hood",
            "hair_color": "#5a3318", "top": "hoodie|tshirt|jacket|dress|apron|uniform",
            "top_color": "#8a3fd0", "bottom_color": "#2b3350",
            "accessory": "none|glasses|bow|backpack|scarf|crown|hat" }],
 "shots": [{ "id": "s01", "narration": "One or two spoken sentences.",
             "set": "<set>", "time": "day|sunset|night",
             "camera": { "move": "static|push_in|pull_out|pan_left|pan_right|orbit|shake", "framing": "wide|medium|close", "target": "<actor id or prop id or 'set'>" },
             "actors": [{ "id": "mia", "spot": "left|center|right|back_left|back_right|front_left|front_right",
                          "facing": "camera|left|right|away|<actor id>", "emotion": "<emotion>", "action": "<action>",
                          "tint": null }],       // hex: whole body recoloured
             "props": [{ "id": "case", "type": "<prop>", "spot": "right", "color": "#b0413e", "scale": 1.0 }],
             "effect": "none|speed_lines|flash|fog|sparkle|dark_vignette",
             "sfx": "none|whoosh|thud|pop|sting|knock|footsteps|sparkle|crack|riser|bell" }]
}
sets: kitchen bedroom living_room classroom school_hall street park shop forest rooftop beach basement
emotions: neutral happy sad scared angry shocked smug crying suspicious laughing
actions: idle walk run jump point wave sit lie_down hold cheer cower fall shadow_act   (shadow_act = the actor's shadow moves on its own)
props: suitcase box door bed table chair lamp book phone cake bucket sign tree car balloon key mirror clock ball trash_can monster gate
Limits: 12-24 shots, 190-270 narration words in total, 1-6 cast, at most 3 actors a shot, one per side (left, center, right; back_left counts as left), first narration line at most 16 words.
Final length must be 62-100 seconds.

## timeline.json (written by voice)
{ "duration": 71.3, "words": [{ "w": "In", "start": 0.12, "end": 0.25, "shot": "s01" }],
  "shots": [{ "id": "s01", "start": 0.0, "end": 4.1 }] }
Shots are contiguous: first starts at 0, each starts where the last ended, last ends at duration.

## Commands
voice:  python3 voice/speak.py story.json OUTDIR            -> voice.wav (48 kHz mono), timeline.json
engine: node engine/render.mjs story.json timeline.json out.mp4 [--fps 30] [--still SECONDS out.png]
        1080x1920, silent H.264, burned-in captions: one big word at a time from timeline.words
music:  python3 music/make.py MOOD SECONDS SEED out.wav     (48 kHz stereo)
        python3 music/sfx.py NAME out.wav                   (every sfx name above)
story:  python3 story/check.py story.json [--history story/history.json]
        python3 story/history.py add story.json             (after a successful upload)
build:  python3 build/make.py story.json                    -> out/<id>/final.mp4 + report.json

## Content rules
Original characters, names and plots. No Roblox avatars, faces, hair assets, logo or name, and no other brand or known character.
For teens and up, PG-13 and safe for YouTube ads: light horror is welcome (eerie, tense, implied threat). No gore, blood, visible injury, sexual content, self-harm, weapons used on people, real people, or dangerous acts viewers could copy. Tone varies between episodes.
Every episode must be a genuinely different story, not the same plot with a new rule.
