# Task: write the next episode of "Strange Block Tales" (episode date {{DATE}})

## What this is
Strange Block Tales is a YouTube Shorts channel of narrated story videos, about 62-100 seconds, vertical, with simple blocky 3D characters in small sets. A narrator voice reads your lines, big captions show one word at a time, and the picture is built **only** from your JSON. Nothing else is added by a human: if it is not in the JSON, it is not in the video. Write one complete, original episode.

## The one hard rule
Every episode must be a **genuinely different story**, not an old plot with new names or a new rule. The channel is not monetized otherwise. Read the history section and build something with a different premise, conflict, turn and ending.

## What makes these Shorts work
1. **First-person narrator.** "I", "my", "our".
2. **A strange rule or a gripping situation in the very first sentence** (at most 16 words). No greeting, no setup before it.
3. **A personal stake** early on: someone or something the narrator could lose.
4. **Escalation with surprising, concrete details.** Each beat raises the last one. "My teacher's shadow dances during tests" beats "shadows did weird things".
5. **A twist that changes the meaning of what came before.** It must be prepared by earlier details, not come from nowhere.
6. **An ending that lands:** a short final line that pays off the opening.
7. **Natural spoken lines, short sentences.** Plain words a voice can say. No narration like "scene: kitchen". One narrator voice reads everything, so introduce speech clearly ("Dad said, ...").
8. **A new picture every 3-6 seconds:** one shot is one or two short sentences, about 7-17 words.
9. **The staging shows what the narration says.** If a line says she cries in the kitchen holding a key: set kitchen, emotion crying, a key prop, camera on her. Only write things these sets, props, emotions and actions can show. The same prop keeps the same id, type and colour across shots; the same character keeps the same look.

## Content rules
- Original characters, names and plot. No brand names, no game or platform names (including the one these blocky characters may remind you of), no known characters, no "bacon hair".
- **PG-13 and safe for YouTube ads**, for teens and up (not small children). Eerie, tense and creepy ideas, an implied threat and a scare are welcome, as long as nothing is extreme.
- Not allowed: gore, blood, a visible injury or a body, torture, a child being hurt or killed on screen, sexual content, self-harm, weapons used on people, strong swearing, real tragedies, real people, dangerous acts a viewer could copy. The program also rejects words like "kill", "blood", "gun" or "suicide" anywhere in the text, even as a figure of speech.
- Horror is an option, not the default. Tones must vary between episodes: funny, warm, eerie, sad, adventurous and so on. The tone of the previous 2 episodes is off limits.
- Title at most 80 characters, true to the video. Description and tags: nothing misleading.

## story.json format
Exactly these keys, no others, none left out. No comments, no trailing commas.

Shortened example (a real episode has 12-24 shots; do not reuse this story):
```
{
 "id": "{{DATE}}-shadow-suitcase",
 "title": "My Shadow Packed a Suitcase",
 "description": "In this town, your shadow does what you're too scared to do.",
 "tags": ["story", "animation", "shorts"],
 "variety": {"rule_family": "shadows", "main_setting": "forest", "stake": "missing-parent", "twist": "helpers-not-threat",
             "ending": "reunion", "narrator_role": "son", "tone": "bittersweet", "structure": "follow-the-mystery"},
 "music": "dreamy",
 "narrator_voice": "male",
 "cast": [{"id": "leo", "role": "narrator", "voice": "narrator", "scale": 0.85, "skin": "#ffd0a0", "hair": "messy",
           "hair_color": "#6b3f1d", "top": "hoodie", "top_color": "#9b4ddb", "bottom_color": "#2b3350", "accessory": "none"}],
 "shots": [{"id": "s01", "narration": "In my town, your shadow does whatever you're too scared to do.",
            "set": "street", "time": "sunset",
            "camera": {"move": "push_in", "framing": "wide", "target": "leo"},
            "actors": [{"id": "leo", "spot": "center", "facing": "camera", "emotion": "neutral", "action": "shadow_act", "tint": null}],
            "props": [{"id": "case", "type": "suitcase", "spot": "right", "color": "#b0413e", "scale": 1.0}],
            "effect": "none", "sfx": "riser"}]
}
```

### Allowed values
- music: dreamy|tense|playful|sad
- narrator_voice: female|male (the voice that reads everything; match the narrator character)
- cast role: narrator|other (exactly one narrator). voice: always "narrator"
- cast scale: 0.7 (child) to 1.15 (adult)
- hair: short|messy|long|bun|ponytail|curly|bald|cap|beanie|hood
- top: hoodie|tshirt|jacket|dress|apron|uniform
- accessory: none|glasses|bow|backpack|scarf|crown|hat
- set: kitchen|bedroom|living_room|classroom|school_hall|street|park|shop|forest|rooftop|beach|basement
- time: day|sunset|night
- camera move: static|push_in|pull_out|pan_left|pan_right|orbit|shake
- camera framing: wide|medium|close
- camera target: the id of an actor or prop **in that shot**, or "set"
- actor spot and prop spot: left|center|right|back_left|back_right|front_left|front_right
- facing: camera|left|right|away, or the id of another actor in the same shot
- emotion: neutral|happy|sad|scared|angry|shocked|smug|crying|suspicious|laughing
- action: idle|walk|run|jump|point|wave|sit|lie_down|hold|cheer|cower|fall|shadow_act (shadow_act = the actor's shadow moves on its own)
- tint: null, or a "#rrggbb" colour that recolours the whole body
- prop type: suitcase|box|door|bed|table|chair|lamp|book|phone|cake|bucket|sign|tree|car|balloon|key|mirror|clock|ball|trash_can|monster|gate
- prop scale: 0.3 to 2.0
- effect: none|speed_lines|flash|fog|sparkle|dark_vignette
- sfx: none|whoosh|thud|pop|sting|knock|footsteps|sparkle|crack|riser|bell
- all colours: "#rrggbb"

### Limits (a program rejects the episode if any is broken)
- id: "{{DATE}}-" plus a short slug, only a-z, 0-9 and hyphens, at most 60 characters.
- 12-24 shots; 1-6 cast; at most 3 actors and 6 props per shot. Actors in one shot must stand on different sides (left, center, right): back_left and front_left both count as left, because one would hide the other.
- Narration 190-270 words in total and 62-100 seconds spoken (about 178 words a minute, pauses included). **Aim for 205-240 words in 16-20 shots.**
- First shot's narration at most 16 words; every other shot at most 25.
- At least 3 different sets, 4 different emotions and 3 different camera moves.
- Cast, shot and prop ids: a-z, 0-9, underscore, at most 24 characters. Unique; a prop id must not equal a cast id or "set".
- The narrator's cast id is their first name (not "narrator", "me" or "kid").
- title at most 80 characters and description at most 500, neither containing < or >. 1-15 tags of at most 30 characters each.
- variety: eight short kebab-case labels (like "talking-objects") that honestly describe your story: rule_family (the kind of strange rule or situation), main_setting, stake, twist, ending, narrator_role, tone, structure.
- main_setting is one of the set names, written with a hyphen if needed (living-room), and must be the set used in the most shots.
- Labels, names, opening words and cast looks listed as off limits below must be avoided. Labels that share a main word count as the same ("living-shadows" = "shadows"), and an opening line may not repeat a listed first four words, even with a different name in it. Renaming a label to dodge the list while telling the same story counts as a repeat.
- Narration that shares many phrases or much vocabulary with a past episode is rejected.

## History
{{HISTORY}}

## What the judge should reward (in this order)
1. **Disqualify** anything that breaks a limit or content rule, uses an off-limits item, or retells a past plot in disguise.
2. A first sentence that makes a stranger stop scrolling.
3. A story that is truly different from every past episode in premise, conflict, twist and ending.
4. A twist that is both surprising and prepared, and changes what earlier shots meant.
5. Escalation with concrete, unexpected details and a clear personal stake; no filler shots.
6. An ending that lands emotionally or comically.
7. Lines that sound natural read aloud; logic that holds with no gaps.
8. Staging that visibly shows each line, with a changing picture.

## What to hand in
Your solution is the story.json **alone, in one code block**. No text before or after it, no second code block, no alternatives.
