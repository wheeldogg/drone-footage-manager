# Living Frame — Sleep & Relaxation Edition

## The Pitch
"Fall asleep to the Atlantic. Every night."

A Living Frame on your bedside table or mounted above the bed, playing slow-motion drone footage of Kerry waves with Vanbient ocean audio. A natural, screen-free alternative to sleep apps. No blue light scrolling. No phone. Just the sea.

---

## Why It Works as a Sleep Aid

### The Science
- **Ocean waves** have a rhythm of ~12-14 cycles per minute — close to resting breathing rate
- **Pink noise** (wave-like sound) is proven to improve deep sleep (Northwestern University study, 2017)
- **Slow visual movement** (waves, clouds) naturally slows eye tracking → drowsiness
- **No blue light spike** — the display runs warm/dim, unlike a phone screen
- **No decisions** — it's not Netflix, you don't choose what to watch, it just... plays

### Compared to Alternatives
| Solution | Problem |
|----------|---------|
| Sleep app on phone | Blue light, notifications, temptation to scroll |
| White noise machine | No visual, clinical feeling |
| TV on timer | Too bright, changing content, ads |
| **Living Frame Sleep** | **Gentle visuals + real ocean sound, dims automatically, no interaction needed** |

---

## Sleep-Specific Features

### Auto-Dimming
Most display boards (including the BuyDisplay one) support brightness control.

**Option A: Timed brightness via smart plug**
- Use a smart plug with timer (€10, Sonoff Mini / Tuya)
- Schedule: full brightness 6pm-10pm, then cut power at 11pm
- Frame goes dark, sound stops — you're already asleep

**Option B: Hardware dimmer (simple)**
- Wire a small potentiometer (volume knob style) on the backlight power line
- Twist to dim the screen for bedtime without killing the audio
- Parts: 10kΩ potentiometer (€1) + knob

**Option C: Light sensor auto-dim (fancy)**
- LDR (light dependent resistor) + transistor on the backlight line
- Room gets dark → screen dims automatically
- Parts: LDR (€0.50) + NPN transistor (€0.50) + resistor
- Total: €1 and 10 minutes of soldering

### Sleep Timer
**Option A: Smart plug timer** (easiest)
- Set to turn off at midnight, turn on at 7am
- Or use phone to control: "Hey Siri, turn off bedroom frame in 45 minutes"

**Option B: 555 Timer circuit**
- Old school. Set a delay of 30/60/90 minutes then cuts power.
- Hardware sleep timer — no app, no WiFi, just a button
- Parts: NE555 chip (€0.50), capacitor, resistor, relay (€2)

**Option C: Physical twist timer**
- Buy a mechanical outlet timer (€5 from any hardware shop)
- Twist to 60 minutes → power cuts automatically
- The simplest possible solution

### Audio-Only Mode
For people who want the sound but not the light:
- Toggle switch #1: Sound on/off
- Toggle switch #2: Screen on/off (cut backlight power)
- Result: frame goes dark but ocean waves keep playing through the speaker
- It's now a premium white noise machine that also looks gorgeous during the day

---

## Sleep Scene Collection

### Designed for Sleep (Slow, Dark, Hypnotic)

| Scene | Description | Visual Speed | Audio |
|-------|-------------|-------------|-------|
| **Night Waves** | Rossbeigh waves under moonlight | Very slow | Deep ocean rumble |
| **Dusk Tide** | Gentle tide at Cromane, purple sky | Slow | Soft lapping water |
| **Rain on Glass** | Drone shot of rain hitting lake surface | Hypnotic | Rain + distant thunder |
| **Cloud Drift** | Slow clouds passing over Caher Mountain | Very slow | Mountain wind |
| **Fog Rolling** | Morning fog rolling through Gap of Dunloe | Dream-like | Silence + birds waking |
| **Starlight Bay** | Dingle Bay at twilight, barely any light | Near-static | Gentle waves only |
| **Ember Sunset** | Last light over Skellig islands | Slow fade | Almost silence |
| **Stream Flow** | River Laune close-up, water flowing | Constant | Water + stones |

### Filming Tips for Sleep Scenes
1. **Shoot late** — golden hour and later, the darker the better
2. **Use ND filters** — longer exposure = smoother, dreamier motion
3. **Minimal camera movement** — hover or extremely slow drift
4. **Lower the drone** — closer to water = more intimate, more sleep-inducing
5. **Audio: record at night** — less bird noise, less wind, purer ocean sound
6. **Loop point matters more** — any jarring cut will wake someone up

### Audio Levels for Sleep
- Daytime viewing: normal volume
- Sleep mode: reduce to ~30-40% volume
- The ocean should be felt as much as heard
- Bass frequencies are key — they carry the "weight" of waves
- Cut any high-frequency spikes (bird calls, etc.) for sleep versions

---

## Product Sizes for Sleep

### Bedside Frame (7-8")
- **The main sleep product**
- Sits on bedside table like an alarm clock
- Small, intimate, doesn't light up the whole room
- Angled stand (like a tablet stand) or wall-mounted
- This is the BuyDisplay 7" board

### Wall Mount Above Bed (10-13")
- Mounted on the wall above or beside the bed
- Bigger, more immersive
- Needs to be dimmable (too bright otherwise)
- Uses the same board + larger display panel
- Premium product

### Desk/Office (7")
- Same frame, marketed differently
- "Bring Kerry to your desk"
- Stress relief during work
- Background ambiance for home office

### Floor Standing (13-15")
- Larger display in a floor-standing easel frame
- Living room piece that doubles as sleep aid
- Carry to bedroom at night
- Premium: €249-349

---

## Size & Display Options — Full Range

### Available Display Sizes (BuyDisplay + Others)

| Size | Resolution | Board Type | Price | Best For |
|------|-----------|-----------|-------|----------|
| **3.5"** | 480×320 | ESP32-S3 built-in | €15-20 | Desk trinket / gift |
| **5"** | 800×480 | HDMI driver board | €20-25 | Small bedside |
| **7"** | 800×480 | BuyDisplay MP4 board | €35-45 | **Main product / bedside** |
| **8"** | 1280×800 | HDMI portable monitor | €40-55 | Premium bedside |
| **10.1"** | 1280×800 | HDMI portable monitor | €50-70 | Wall mount / desk |
| **13.3"** | 1920×1080 | Portable USB-C monitor | €70-100 | Large wall mount |
| **15.6"** | 1920×1080 | Portable monitor or laptop panel | €60-90 | Statement piece |

### For the MP4 Board Approach (No Pi)
The BuyDisplay-style MP4 boards come in these sizes:
- 4.3" (480×272) — €20
- 5" (800×480) — €25
- **7" (800×480) — €35-45** ← sweet spot
- 7" (1024×600) — €40-50
- 10.1" (1024×600) — €50-60

### For HDMI Display + Separate Player
If you want higher res or bigger screens, pair:
- Any HDMI portable monitor (8"-15.6")
- With a €10 standalone MP4 player stick/board
- Search: "1080P media player mini HDMI USB SD auto loop"
- These are tiny (USB-stick sized) players that output HDMI

---

## Complete Product Line

### Kerry From Above — Living Frame Range

| Product | Size | Screen | Power | Sound | Price |
|---------|------|--------|-------|-------|-------|
| **Mini** | 3.5" | ESP32 built-in | USB-C | Tiny speaker | **€49** |
| **Bedside** | 7" | BuyDisplay MP4 | USB-C / Battery | Built-in | **€149** |
| **Bedside+** | 7" | BuyDisplay MP4 | 20K battery | Built-in + dimmer | **€199** |
| **Classic** | 10" | HDMI monitor | USB-C | External speaker | **€199** |
| **Large** | 13" | Full HD monitor | USB-C | Quality speaker | **€249** |
| **Statement** | 15.6" | Full HD | USB-C | Stereo speakers | **€349** |
| **Custom** | Any | Your location | USB-C | Premium | **€400+** |
| **Digital Pack** | — | Your device | — | Included | **€15** |
| **Sleep Pack** | — | 8 sleep scenes + audio | — | Included | **€25** |

### Bundle Deals
| Bundle | Contents | Price | Saving |
|--------|----------|-------|--------|
| **Sleep Kit** | Bedside 7" + Sleep scenes + mechanical timer | €169 | €30 |
| **Airbnb Starter** | 2× Classic 10" + 5 scenes each | €349 | €49 |
| **Airbnb Pro** | 3× Large 13" + custom shoot | €649 | €100 |
| **Gift Set** | Mini 3.5" + gift box + 3 scenes | €59 | — |

---

## Marketing Angles

### Sleep Aid Market
- "The natural sleep machine"
- "Fall asleep to real ocean waves, not a phone app"
- "No screen addiction — it plays waves, that's it"
- Target: insomnia sufferers, meditation/mindfulness crowd, parents
- Hashtags: #sleepaid #naturalsleep #oceansounds #nosleep #kerrylife

### Wellness / Meditation
- "Your window to the Wild Atlantic Way"
- Yoga studios, therapy rooms, meditation spaces
- Dentist waiting rooms (calming!)
- Hospital wards (proven to reduce anxiety)

### Homesickness / Diaspora
- "Take Kerry with you"
- Irish abroad who miss home
- Gift from parents to kids in Australia/US/UK
- Christmas, emigration gifts, birthdays
- This is emotionally powerful marketing

### Interior Design
- "Living art for modern spaces"
- Interior designers, home staging
- Show homes, hotel lobbies
- Art galleries (the "is it a video?" conversation starter)

### Airbnb / Hospitality
- Already covered — your strongest market
- "The first thing guests mention in their reviews"

---

## Next Steps for Tonight

Everything is documented. Here's what you've got:

### Files Created Tonight
1. `LIVING_FRAME_BUILD.md` — Original build guide (Pi focus)
2. `LIVING_FRAME_OPTIONS.md` — 8 hardware options compared
3. `LIVING_FRAME_V1_BUILD.md` — Actual V1 BuyDisplay board build with step-by-step assembly
4. `LIVING_FRAME_SLEEP_EDITION.md` — This file. Sleep aid angle, sizes, product line, marketing

### On the Website (http://192.168.0.69:8000)
- `/` — Kerry From Above landing page
- `/gallery/` — Photo gallery with watermarks + staff browse mode
- `/living-frames/` — Interactive product page with frame mockup + demo
- `/frame-player/` — Full-screen Living Frame player demo
- `/contact/` — Contact form (saves to DB)
- `/about/` — About page with pricing
- `/admin/` — Django admin for managing everything

### What To Do This Weekend
1. Create 3 seamless video loops from your best drone footage (ffmpeg)
2. Record matching Vanbient audio next time you're at the coast
3. Build iPad/tablet prototype (30 min)
4. Film the prototype, take photos for the website
5. Order the BuyDisplay 7" board
6. Tell people about it

---

*"The sea, once it casts its spell, holds one in its net of wonder forever." — Jacques Cousteau*

*Now put that spell on a wall and sell it.* 🌊
