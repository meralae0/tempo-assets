# EN11 — Nano Banana 3 in the FREE Gemini app (17/12/2026)
Account: alaemer87 (gemini.google.com/u/0, shows "Mettre à niveau" = free tier). New Images page /u/0/image (tabs Sélection, Changer le style, Concevoir, Visualiser, Créateurs).
Facts (press): Nano Banana 3 launched 8 Dec 2026, all Gemini users 18+, free users up to 4 images at once (Pro/Ultra 10); editor tools Restyle, Select, Resize (16:9, 4:3, 1:1, 3:4, 9:16), Erase; transparent backgrounds; SynthID + C2PA on every image.
Inputs (Pexels free license, no people): src/nb3_sofa.jpg (27383726, 1920x1080), nb3_cups.jpg (28509629), nb3_alley.jpg (23172016, Chefchaouen), nb3_crafts.jpg (33900140, Chefchaouen).
No screen recording (Alae asked to stop recording): stills + animated edit.

## Run on camera (REC tab capture of the Gemini tab, 1920x806 30 fps; marks = seconds into the recording)
- T1 @23-88: new chat from Images page, upload nb3_sofa.jpg, prompt "Change only the sofa to dark green velvet. Keep everything else exactly the same." → "Création de votre image avec Nano Banana 3" → result in 16.8 s (first try off-camera: result 1344x756; pixel diff vs original: 20.0 % of pixels changed, left 35 % of the frame only 1.4 % → rest kept).
- T2 @88-186: "Modifier" opens the editor (tools: Changer le style, brush?, Sélectionner, Redimensionner, Effacer). Sélectionner analyses the image and lists objects: Canapé vert, Plante monstera, Couverture beige, Lampadaire, Petite table d'appoint… Clicking "Couverture beige" → RECOLORER swatches + text box + trash. Trash → "Suppression…" → blanket removed, sofa back rebuilt, 31.3 s.
- T3 @186-220: Redimensionner 16:9/4:3/1:1/3:4/9:16 → 9:16 → "Redimensionnement…" 13.1 s: ceiling + rug invented, right arm of the sofa now cut by the frame.
- T4 @220-268: Effacer (brush + size slider): 3 strokes over the blurred curtain in the foreground → "Effacement…" 16.8 s → wall rebuilt.
- Total edit time for T1-T4 ≈ 16.8+31.3+13.1+16.8 = 78.0 s. Download = 756x1344 JPEG (out/t4_final_916.jpg).
- T5 @313-406: new chat, nb3_cups.jpg, "Cut out the front cup with its saucer and put it on a transparent background, as a PNG for my online shop." → 15.8 s → download = PNG RGBA 831x1248, 82.4 % fully transparent pixels, 0.4 % semi (clean edges). Gemini rewrote my prompt internally ("An isolated, clean cut-out of the single front-most ceramic…").
- T6 @406-506: new chat, nb3_alley.jpg (1920x2560), "Add a small hand-painted wooden sign on the blue wall that says "Welcome to Chefchaouen" in white letters. Keep everything else the same." → 31.2 s → sign spelled correctly "Welcome to Chefchaouen". Download 864x1152 JPEG.
- LIMIT seen: downloads come back smaller than the uploads on the free account (1920x1080 → 1344x756; 1920x2560 → 864x1152). Press: NB3 native 1K/2K, upscale 4K/8K (not tested here).
- Recording: /home/claude/b23/rec.webm (96.6 MB, 1920x862), ends at mark 506 s.
