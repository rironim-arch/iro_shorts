# IRO WHAT IF engine
Status: design baseline; renderer and integration not implemented.
Each episode supplies a JSON manifest with title, duration, scenes (duration, environment, actors, actions, camera, captions, timeline, audio cues), and narration artifact reference.
Production: 1080x1920, 30 fps, 120 seconds. Preview: 540x960, 15 fps. No BGM. Gemini Charon narration at 1.15x.
Reuse geometry and animation helpers from blender/whatif_men_full.py and blender/whatif_dog_full.py; isolate episode-specific geometry from shared helpers. Blender 4.3 compatibility must be verified (legacy Eevee settings differ).
Render each scene in an independent GitHub Actions job; compose ordered clips with FFmpeg, captions and narration. Verify frame counts, duration, dimensions, audio presence and preview contact sheet before publishing.
Do not upscale a preview and label it native FHD. Do not publish automatically before review.
First episode: no sleep; existing voice artifact run 51544174870. Preserve existing branches and workflows.
