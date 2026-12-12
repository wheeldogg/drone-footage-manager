# Living Frame V1 — Actual Build Spec

## The Board: BuyDisplay 7" MP4/HDMI Player
**URL:** https://www.buydisplay.com/7-inch-800x480-touch-display-with-usb-mp4-hdmi-video-player-board

### What You Get
- 7" IPS LCD (800×480)
- Built-in MP4 decoder — plays H.264 video from USB stick or SD card
- Auto-play on power (configurable: loop single file, loop all, shuffle)
- HDMI input (can also receive from Pi/laptop)
- Touchscreen (bonus — scene selection!)
- Built-in audio amp + speaker header
- USB-C or micro USB power (5V)
- Board dimensions: roughly 165×100mm (the screen itself)

### What You DON'T Need
- ❌ No Raspberry Pi
- ❌ No operating system
- ❌ No SD card flashing
- ❌ No coding
- ❌ No HDMI cables
- All-in-one: screen + player + controller on one board

---

## Power Analysis

### Typical Draw for 7" IPS + MP4 Decoder
| Component | Current Draw (5V) |
|-----------|-------------------|
| 7" IPS backlight | ~300-400mA |
| LCD driver IC | ~50mA |
| MP4 decode chip | ~100-150mA |
| Audio amp (idle) | ~20mA |
| Audio amp (playing) | ~80-150mA |
| **Total (no sound)** | **~450-600mA** |
| **Total (with sound)** | **~550-750mA** |

Let's say **~600mA average** (video loop, no sound) and **~700mA** with sound.

### Battery Life by Power Bank Size

| Power Bank | Capacity | Real Output* | No Sound | With Sound |
|-----------|----------|-------------|----------|------------|
| 5,000 mAh | Small/pocket | ~3,250 mAh | **~5.4 hours** | ~4.6 hours |
| 10,000 mAh | Standard | ~6,500 mAh | **~10.8 hours** | ~9.3 hours |
| 20,000 mAh | Large | ~13,000 mAh | **~21.7 hours** | ~18.6 hours |
| 26,800 mAh | XL | ~17,400 mAh | **~29 hours** | ~24.9 hours |

*Real output is ~65% of rated capacity due to voltage conversion losses (3.7V cell → 5V USB output)*

### 🎯 Sweet Spots
- **10,000 mAh** (your Lego light power bank) → **~11 hours without sound**. That's a full day on display, charge overnight.
- **20,000 mAh** → **~22 hours**. Almost a full 24-hour cycle. For an Airbnb, plug in overnight = runs all day.
- **26,800 mAh** (Anker PowerCore) → **~29 hours**. Could genuinely run unplugged for over a day.

### Power Recommendations

#### For Home / Always Plugged In
Just use a USB-C cable. A 5V 2A phone charger is plenty. Cable out the bottom of the frame, tidy with cable channel on wall. Zero battery needed.

#### For Portable / Events / Markets
- 10,000 mAh: ~€15, slim, good for a full day
- 20,000 mAh: ~€25, heavier, nearly 24 hours
- Velcro the power bank to the back of the frame

#### For Airbnb (Hybrid)
Best of both: USB-C cable plugged in normally, but a 10,000 mAh bank on the back as backup. If guest unplugs it (to charge their phone 🙄), the frame keeps running.

---

## USB Stick Setup

### File Structure
```
USB Drive (FAT32)
├── 01_rossbeigh_waves.mp4
├── 02_gap_of_dunloe.mp4
├── 03_cromane_sunset.mp4
├── 04_dingle_bay.mp4
└── autoplay.cfg   (if board supports config file)
```

### Board Settings (typical for these MP4 boards)
Most BuyDisplay/generic MP4 boards have a settings menu (via buttons or touch):
- **Play Mode:** Loop All / Loop Single / Sequential
- **Auto Play:** ON (starts playing when powered on)
- **Screen Saver:** OFF
- **Audio Output:** Speaker / Line Out / Both
- **Volume:** Set to desired level

### Video Preparation
```bash
# Optimal encoding for the board (800x480, H.264 Baseline)
ffmpeg -i drone_raw.mp4 \
  -vf "scale=800:480:force_original_aspect_ratio=decrease,pad=800:480:(ow-iw)/2:(oh-ih)/2:black" \
  -c:v libx264 -profile:v baseline -level 3.1 \
  -preset slow -crf 20 \
  -c:a aac -b:a 128k \
  -movflags +faststart \
  scene_rossbeigh.mp4

# Create seamless forward+reverse loop first
ffmpeg -i drone_clip.mp4 \
  -filter_complex "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0" \
  -c:v libx264 -preset slow -crf 18 \
  temp_loop.mp4

# Then scale for the display
ffmpeg -i temp_loop.mp4 \
  -vf "scale=800:480" \
  -c:v libx264 -profile:v baseline \
  -preset slow -crf 20 \
  -c:a aac -b:a 128k \
  01_rossbeigh_waves.mp4

# Add Vanbient audio to a silent video loop
ffmpeg -i video_loop_silent.mp4 -i vanbient_rossbeigh.wav \
  -c:v copy -c:a aac -b:a 128k -shortest \
  01_rossbeigh_waves.mp4
```

### Resolution Notes
- The display is 800×480 (WVGA) — no need to feed it 4K
- Encoding at 800×480 means tiny file sizes (~30-50MB per minute)
- A 32GB USB stick holds **hundreds** of scenes at this resolution
- Smaller files = less power for decoding = longer battery life

---

## Bill of Materials — V1 Living Frame

| # | Part | Source | Price |
|---|------|--------|-------|
| 1 | BuyDisplay 7" MP4/HDMI Touch Board | buydisplay.com | ~€35-45 |
| 2 | 32GB USB stick (SanDisk Ultra Fit) | Amazon | €8 |
| 3 | 3W 8Ω mini speaker (40mm) | AliExpress / Amazon | €3 |
| 4 | Toggle switch (mini, for audio) | Amazon | €2 |
| 5 | Shadow box frame 20×25cm or A4 | IKEA / craft shop | €10-20 |
| 6 | Black foam board (matting) | €3 | Art shop |
| 7 | Wire, solder, heat shrink | €3 | Already have? |
| 8 | USB-C cable (flat, 2m) | Amazon | €5 |
| **TOTAL (plugged in)** | | | **€69-89** |
| 9 | 10,000 mAh power bank (optional) | Amazon | €15 |
| 10 | 20,000 mAh power bank (optional) | Amazon | €25 |

### Sell Prices
| Version | Cost | Price | Margin |
|---------|------|-------|--------|
| Living Frame 7" (plugged in) | €80 | €149 | €69 |
| Living Frame 7" + 10K battery | €95 | €179 | €84 |
| Living Frame 7" + 20K battery | €105 | €199 | €94 |
| Digital scenes pack (5 videos) | €0 | €15 | €15 |
| Custom shoot + frame | €80 + time | €350+ | €270+ |

---

## Assembly Guide (Step by Step)

### Tools Needed
- Soldering iron (for speaker wires + toggle switch)
- Craft knife or box cutter (for foam board)
- Ruler + pencil
- Hot glue gun (optional but handy)
- Wire strippers

### Step 1: Prepare the Frame
```
1. Buy shadow box frame (needs ~20-25mm depth)
2. Remove glass (or keep if screen fits behind it)
3. Measure the inner dimensions
4. Cut foam board to match inner dimensions
5. Cut a rectangle in the foam board for the screen
   - The BuyDisplay 7" active area is ~154×86mm
   - Cut the hole ~150×85mm (snug fit)
   - Centre it, or offset slightly up (looks better)
6. Paint foam board edges with black marker (no white showing)
```

### Step 2: Mount the Display
```
1. Place the display board face-down
2. Apply foam tape around the screen edges (on the back of the PCB)
3. Press the foam board matting onto the tape (screen shows through hole)
4. Flip over — screen should sit flush in the foam board cutout
5. The PCB and connectors now stick out the back
```

### Step 3: Wire the Speaker + Switch
```
         ┌──────────┐
Audio ──→│  Toggle   │──→ Speaker (+)
Jack     │  Switch   │
         └──────────┘
                         Speaker (-)──→ Audio GND

1. Solder wire from audio output (+) to toggle switch
2. Solder wire from toggle switch to speaker (+)
3. Solder speaker (-) to audio GND
4. Test: power on, play video — flip switch, sound on/off

Optional: add a tiny LED next to the switch so you can see
when sound is on (wire LED + resistor in parallel with speaker)
```

### Step 4: Mount Everything in Frame
```
Side view of assembled frame:

    ┌─────────────────────────┐  ← Frame front (oak)
    │  ░░░░░░░░░░░░░░░░░░░░  │  ← Foam board matting
    │  ░┌─────────────────┐░  │
    │  ░│                 │░  │  ← Screen visible
    │  ░│     DISPLAY     │░  │
    │  ░│                 │░  │
    │  ░└─────────────────┘░  │
    │  ░░░░░░░░░░░░░░░░░░░░  │
    │─────────────────────────│
    │  PCB + USB + Speaker    │  ← Behind the foam board
    │  ┌─────┐  🔊  ╍╍USB╍╍→ │  ← USB out bottom
    │  │Board│     ⊘ switch   │
    │  └─────┘                │
    │─────────────────────────│  ← Back panel (MDF/cardboard)
    │  🔋 Power bank (velcro) │  ← Optional battery
    └─────────────────────────┘

1. Seat the matting+display assembly into the frame
2. Speaker goes behind the foam board (sound passes through)
   - Or drill a few tiny holes in the foam board behind speaker position
3. Route USB cable out a small notch in the bottom of the frame
4. Toggle switch: drill a 6mm hole in the side of the frame
5. Close up the back with the frame's backing board
6. Cut a small slot in the backing for the USB cable
```

### Step 5: Load Content
```
1. Format USB stick as FAT32
2. Copy your seamless loop MP4s:
   - 01_rossbeigh_waves.mp4
   - 02_gap_of_dunloe.mp4
   - 03_cromane_sunset.mp4
3. Insert USB into board
4. Power on
5. Set board to "Auto Play" + "Loop All"
6. Done. It's a Living Frame.
```

### Step 6: Optional Battery Pack
```
1. Stick velcro strip on back of frame
2. Stick matching velcro on power bank
3. Attach power bank to back of frame
4. Short USB-C cable from bank to board
5. Hang on wall — no cables visible!
6. Charge bank overnight (or swap banks)
```

---

## Portable/Battery Design Ideas

### Design A: Detachable Battery Sled
- 3D print or build a small tray that clips onto the back of the frame
- Holds a standard power bank
- Easy to remove for charging
- Frame stays on wall, you just swap the bank

### Design B: Built-In 18650 Pack
- 4× 18650 cells (recoverable from old laptop batteries)
- 4 × 3,400mAh = 13,600mAh (~8,800 real @ 5V)
- ~14-15 hours runtime
- TP4056 charging module (€1) for USB-C charge-in
- BMS board (€2) for safety
- Total cost: ~€10 for the battery pack
- Downside: need soldering skills, safety awareness

### Design C: Power-Over-Ethernet Look
- Use a flat white USB-C cable
- Run it behind picture rail / along ceiling line
- Paint over with wall paint
- Invisible power — looks truly wireless

---

## Scene Design Ideas

### Filming Tips for Perfect Loops
1. **Lock the drone position** — hover, don't pan (easiest to loop)
2. **Shoot 2-3 minutes** minimum per scene
3. **Ocean scenes:** waves have a natural rhythm — find where a wave cycle repeats
4. **Cloud scenes:** slow movement loops beautifully with crossfade
5. **Sunset scenes:** tricky (light changes) — shorter loops work better
6. **Forward+reverse** is the cheat code — works for almost everything

### Scene Collection Plan (10 Scenes for Launch)
| # | Scene | Location | Best Time | Type |
|---|-------|----------|-----------|------|
| 1 | Rossbeigh Waves | Rossbeigh Beach | Any (tide in) | Ocean + Sound |
| 2 | Gap of Dunloe Clouds | Gap of Dunloe | Overcast day | Mountain + Wind |
| 3 | Cromane Sunset | Cromane Pier | Golden hour | Estuary + Birds |
| 4 | Dingle Bay Morning | Dingle Harbour | Early morning | Harbour + Boats |
| 5 | Killorglin Snow | Killorglin Bridge | Winter | Town + Silence |
| 6 | Caher Mountain | Caher Pass | Clear day | Peak + Wind |
| 7 | Atlantic Storm | Bray Head / Valentia | Stormy day | Drama + Crash |
| 8 | Inch Beach | Inch Strand | Low tide | Sand + Gentle |
| 9 | Skellig View | Portmagee | Clear evening | Islands + Calm |
| 10 | River Laune | Killorglin | Any | River + Flow |

### Vanbient Audio Pairing
Each scene gets a matching Vanbient track recorded at the same location:
- Same session: fly drone, then record 10 min audio with Zoom H6E
- Clean up in Audacity: remove any sudden noises, normalize levels
- Create seamless audio loop (crossfade end into beginning)
- Export as AAC 128kbps (good quality, small file)
- Embed in the MP4 or play separately

---

## Your Weekend Build Plan

### Saturday Morning (2 hours)
1. ☐ Order the BuyDisplay board (if not already — it'll take a week from them)
2. ☐ Go to IKEA / craft shop — buy a shadow box frame
3. ☐ Meanwhile: create 3 seamless video loops from existing drone footage
4. ☐ Use the ffmpeg commands above
5. ☐ Load onto a USB stick

### While Waiting for Board (This Week)
1. ☐ iPad Mini / Fire tablet prototype (use what you have)
2. ☐ Film the prototype for the website
3. ☐ Take nice photos of it on the wall
4. ☐ Record Vanbient audio at 2-3 locations next time you fly

### When Board Arrives
1. ☐ Test it works (plug in, insert USB, should auto-play)
2. ☐ Wire up speaker + toggle switch
3. ☐ Mount in frame
4. ☐ Test with power bank — time the battery life
5. ☐ Photograph the finished product
6. ☐ Update the website with real photos
7. ☐ You have a product. Start selling.

---

## Cost Summary: Your First Living Frame

| Item | Cost |
|------|------|
| BuyDisplay 7" MP4 board | ~€40 |
| USB stick 32GB | €8 |
| Small speaker | €3 |
| Toggle switch + wire | €3 |
| IKEA frame | €10 |
| Foam board | €3 |
| **Total V1 prototype** | **~€67** |
| Add 10K power bank | +€15 = **€82** |
| Add 20K power bank | +€25 = **€92** |

**Sell at €149-199. That's a real product with real margins.**

---

*The beauty of this build: if the BuyDisplay board dies in 3 years, you swap it for another €40 board. The frame, the content, the concept — that's all yours forever. The tech is disposable. The art isn't.*
