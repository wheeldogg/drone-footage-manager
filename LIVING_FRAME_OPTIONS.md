# Living Frame — Full Options Deep Dive

## The Product Vision
A framed screen on your wall showing endlessly looping 4K drone footage of Kerry — waves, clouds, sunsets. Press a button for ambient ocean sound. It's not a TV. It's not a photo. It's living art.

---

## OPTION 1: Fire Tablet Build (Fastest, Cheapest Prototype)

### Hardware
| Part | Model | Price | Source |
|------|-------|-------|--------|
| Tablet | Amazon Fire HD 8 (used/refurb) | €25-40 | DoneDeal / CEX / eBay |
| Tablet | Amazon Fire HD 10 (used/refurb) | €40-60 | DoneDeal / CEX / eBay |
| Tablet | iPad Mini 2 (used) | €30-50 | DoneDeal / eBay |
| Frame | IKEA SANNAHED deep frame 25x25cm | €10 | IKEA |
| Frame | IKEA RIBBA frame 21x30cm | €8 | IKEA |
| Frame | Custom shadow box from craft shop | €15-30 | Vibes & Scribes / Hickeys |
| Speaker | JBL Go 3 (Bluetooth, tiny) | €30 | Amazon |
| Speaker | Amazon Echo Dot (double as speaker) | €25 | Amazon |
| Speaker | No-name mini BT speaker | €10 | Amazon / AliExpress |
| Adhesive | 3M Command strips (wall mount) | €5 | Any hardware |
| Cable | USB-C flat cable (white/black) | €5 | Amazon |

### Total: €60-120 depending on choices

### Software Setup (Fire Tablet)
```
1. Settings → Display → Screen timeout → Never
2. Settings → Display → Brightness → 60-70% (saves battery/heat)
3. Install VLC from Amazon Appstore
4. Transfer video via USB or download from Dropbox
5. VLC → Open video → Menu → Repeat mode ON
6. Landscape orientation lock ON

Optional (more polished):
7. Install "Fully Kiosk Browser" (€6 one-time)
   - Lock to a local HTML page that autoplays video
   - Hides status bar, nav buttons
   - Prevents accidental exit
   - Can set schedule (on at 7am, off at 11pm)
   - Remote admin via web interface
```

### Software Setup (iPad Mini)
```
1. Settings → Display → Auto-Lock → Never
2. Transfer video via AirDrop or iCloud
3. Open in Photos or VLC
4. Enable Guided Access: Settings → Accessibility → Guided Access
5. Triple-click home button to lock into VLC
6. Loop video

Alternative:
- Use a webapp served from your Django app
- iPad opens http://192.168.x.x:8000/living-frame-player/
- HTML5 video with autoplay + loop
- This way you can update scenes remotely!
```

### Frame Assembly
```
Materials:
- Shadow box frame (at least 2cm depth)
- Black card/foam board for matting
- Velcro strips or foam tape

Steps:
1. Remove glass from frame
2. Cut foam board with rectangle hole slightly smaller than tablet screen
3. Place tablet face-up in frame
4. Foam board goes on top, hiding the tablet bezel
5. Route USB cable out bottom (small notch in frame backing)
6. Secure with foam tape
7. Hang on wall, plug in USB below

Pro tips:
- Use a flat USB cable (less visible)
- White cable on white wall, black on dark
- Cable channel/conduit down wall for clean look (€3 from hardware shop)
- For rentals: hide cable behind furniture
```

### Pros & Cons
✅ Build in 30 minutes
✅ Touchscreen — tap to switch scenes
✅ Good speakers built in
✅ Can run a webapp (updatable remotely)
✅ WiFi built in — download new scenes
❌ Thicker than a proper display panel
❌ Battery degrades when always plugged in (but still works on power)
❌ Fire tablets can be sluggish
❌ Bezel might be visible around edges

---

## OPTION 2: Raspberry Pi Build (Best for Selling)

### Hardware Variants

#### 2A: Pi Zero 2 W — Ultra Compact
| Part | Price | Notes |
|------|-------|-------|
| Raspberry Pi Zero 2 W | €18 | 1GHz quad-core, WiFi, BT |
| 8" IPS Display (Waveshare/generic) | €35-55 | 1280x800, HDMI input |
| Mini HDMI to HDMI cable (15cm) | €5 | Short as possible |
| 32GB microSD (Samsung EVO) | €8 | Class 10 / A1 |
| USB-C PSU (5V 3A) | €10 | Official Pi PSU best |
| Small speaker (3W, 3.5mm or I2S) | €5-10 | MAX98357A I2S amp board is cleanest |
| Tactile button + wire | €2 | GPIO press button |
| Frame (shadow box) | €10-25 | IKEA or custom |
| **Total** | **€93-133** | |

#### 2B: Pi 4 / Pi 5 — Full Power
| Part | Price | Notes |
|------|-------|-------|
| Raspberry Pi 4 (2GB) | €40 | Handles 4K, dual HDMI |
| Raspberry Pi 5 (4GB) | €60 | Overkill but future-proof |
| 10-13" IPS Display | €50-80 | Bigger = more impact |
| HDMI cable | €5 | |
| 64GB microSD | €10 | Room for many scenes |
| Speaker + amp | €10-15 | Better sound quality |
| Buttons (x2) + wiring | €5 | Sound + scene switch |
| Frame | €15-30 | Larger frame |
| **Total** | **€135-225** | |

#### 2C: Pi + Official 7" Touchscreen
| Part | Price | Notes |
|------|-------|-------|
| Raspberry Pi 4 | €40 | |
| Official 7" Touch Display | €65 | 800x480 (low res but officially supported) |
| Case/mount | €10 | Touch to switch scenes! |
| Speaker | €10 | |
| Frame | €15 | |
| **Total** | **€140** | Touch to cycle scenes is cool |

### Software Stack

#### Option A: pi_video_looper (Simplest)
```bash
# Adafruit's battle-tested video looper
# https://github.com/adafruit/pi_video_looper

# Install on Pi OS Lite
sudo apt update && sudo apt install -y git python3
git clone https://github.com/adafruit/pi_video_looper.git
cd pi_video_looper && sudo ./install.sh

# Config: /boot/video_looper.ini
[video_looper]
model = directory
audio_output = alsa  # or hdmi

[directory]
path = /home/pi/videos

# Drop your .mp4 files in /home/pi/videos
# Pi boots and plays them instantly, loops forever
# No desktop, no UI, just video
```

#### Option B: Custom Python Player (More Control)
```python
#!/usr/bin/env python3
"""
living_frame.py — Custom video looper with sound toggle + scene switching
"""
import subprocess
import RPi.GPIO as GPIO
import os
import signal
import time

# Config
VIDEO_DIR = "/home/pi/videos"
AUDIO_DIR = "/home/pi/audio"
SOUND_BTN = 17   # GPIO pin for sound toggle
SCENE_BTN = 27   # GPIO pin for scene switch
LED_PIN = 22     # Optional LED indicator

# State
scenes = sorted([f for f in os.listdir(VIDEO_DIR) if f.endswith('.mp4')])
current_scene = 0
sound_on = False
video_proc = None
audio_proc = None

def setup_gpio():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(SOUND_BTN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(SCENE_BTN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(LED_PIN, GPIO.OUT)
    GPIO.output(LED_PIN, GPIO.LOW)

def play_video(scene_file):
    global video_proc
    if video_proc:
        video_proc.terminate()
        video_proc.wait()
    
    path = os.path.join(VIDEO_DIR, scene_file)
    # mpv is better than omxplayer on Pi 4/5
    video_proc = subprocess.Popen([
        'mpv', '--loop=inf', '--no-osd-bar', '--fs',
        '--no-input-default-bindings', '--hwdec=auto',
        '--audio=no',  # Audio handled separately
        path
    ])

def toggle_sound(channel):
    global sound_on, audio_proc
    time.sleep(0.05)  # Debounce
    if GPIO.input(SOUND_BTN) == GPIO.LOW:
        sound_on = not sound_on
        GPIO.output(LED_PIN, GPIO.HIGH if sound_on else GPIO.LOW)
        
        if sound_on:
            scene_name = scenes[current_scene].replace('.mp4', '')
            audio_file = os.path.join(AUDIO_DIR, f"{scene_name}.mp3")
            if os.path.exists(audio_file):
                audio_proc = subprocess.Popen([
                    'mpv', '--loop=inf', '--no-video', audio_file
                ])
        else:
            if audio_proc:
                audio_proc.terminate()
                audio_proc = None

def next_scene(channel):
    global current_scene
    time.sleep(0.05)  # Debounce
    if GPIO.input(SCENE_BTN) == GPIO.LOW:
        current_scene = (current_scene + 1) % len(scenes)
        play_video(scenes[current_scene])
        
        # Restart audio if sound is on
        if sound_on:
            toggle_sound(None)  # Stop
            toggle_sound(None)  # Start with new scene

def main():
    setup_gpio()
    GPIO.add_event_detect(SOUND_BTN, GPIO.FALLING, callback=toggle_sound, bouncetime=300)
    GPIO.add_event_detect(SCENE_BTN, GPIO.FALLING, callback=next_scene, bouncetime=300)
    
    print(f"Living Frame started. {len(scenes)} scenes loaded.")
    play_video(scenes[current_scene])
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        GPIO.cleanup()
        if video_proc: video_proc.terminate()
        if audio_proc: audio_proc.terminate()

if __name__ == '__main__':
    main()
```

#### Option C: Web-Based Player (Remote Updatable)
```html
<!-- /home/pi/webapp/index.html -->
<!-- Served by nginx, Pi opens in Chromium kiosk mode -->
<!DOCTYPE html>
<html>
<head>
    <style>
        * { margin:0; padding:0; overflow:hidden; background:#000; }
        video { width:100vw; height:100vh; object-fit:cover; }
        #sound-btn {
            position:fixed; bottom:20px; right:20px;
            width:50px; height:50px; border-radius:50%;
            background:rgba(255,255,255,0.2); border:none;
            color:white; font-size:24px; cursor:pointer;
            opacity:0; transition:opacity 0.3s;
        }
        #sound-btn:hover, body:hover #sound-btn { opacity:1; }
    </style>
</head>
<body>
    <video id="vid" autoplay muted loop playsinline>
        <source src="scenes/rossbeigh_waves.mp4" type="video/mp4">
    </video>
    <audio id="aud" loop src="audio/rossbeigh_waves.mp3"></audio>
    <button id="sound-btn" onclick="toggleSound()">🔇</button>
    
    <script>
        const vid = document.getElementById('vid');
        const aud = document.getElementById('aud');
        const btn = document.getElementById('sound-btn');
        const scenes = [
            {video:'scenes/rossbeigh_waves.mp4', audio:'audio/rossbeigh_waves.mp3', name:'Rossbeigh'},
            {video:'scenes/gap_of_dunloe.mp4', audio:'audio/gap_of_dunloe.mp3', name:'Gap of Dunloe'},
            {video:'scenes/cromane_sunset.mp4', audio:'audio/cromane_sunset.mp3', name:'Cromane'},
        ];
        let current = 0;
        let soundOn = false;
        
        function toggleSound() {
            soundOn = !soundOn;
            if (soundOn) {
                vid.muted = false;
                aud.play();
                btn.textContent = '🔊';
            } else {
                vid.muted = true;
                aud.pause();
                btn.textContent = '🔇';
            }
        }
        
        // Double-tap to switch scene
        let lastTap = 0;
        document.addEventListener('touchend', (e) => {
            const now = Date.now();
            if (now - lastTap < 300) {
                current = (current + 1) % scenes.length;
                vid.src = scenes[current].video;
                aud.src = scenes[current].audio;
                vid.play();
                if (soundOn) aud.play();
            }
            lastTap = now;
        });
    </script>
</body>
</html>
```

```bash
# Auto-start Chromium in kiosk mode on boot
# /etc/xdg/lxsession/LXDE-pi/autostart
@chromium-browser --kiosk --noerrdialogs --disable-infobars \
  --disable-session-crashed-bubble --incognito \
  http://localhost/index.html
```

---

## OPTION 3: Android TV Stick (Slimmest Profile)

### Hardware
| Part | Price | Notes |
|------|-------|-------|
| X96S Android TV Stick | €30-40 | Amlogic S905Y2, 4GB RAM, WiFi |
| 10" IPS Display (slim, HDMI) | €45-65 | Look for "portable monitor" on Amazon |
| Mini USB speaker | €8 | Plugs into display's audio jack |
| Frame | €15-25 | |
| **Total** | **€98-138** | |

### Setup
```
1. Plug stick into display HDMI port
2. Install "Fully Kiosk Browser" from Play Store
3. Host video player HTML on your Django app
4. Point Fully Kiosk to your URL
5. Display loops video, stick handles playback
6. Update scenes remotely by changing what your server serves!
```

### Pros & Cons
✅ Thinnest possible form factor
✅ WiFi — update scenes remotely
✅ Android ecosystem (lots of apps)
✅ Powerful enough for 4K
❌ Can be unreliable (cheap Android sticks)
❌ Two devices to power (stick + display)
❌ No built-in speaker

---

## OPTION 4: Repurposed Laptop Screen (Cheapest Large Display)

### Hardware
| Part | Price | Notes |
|------|-------|-------|
| Old laptop screen (15.6" IPS) | FREE | From a dead laptop |
| LCD Controller Board (eBay) | €15-25 | Match to your screen's model number |
| Raspberry Pi Zero 2 W | €18 | |
| Speaker + amp | €10 | |
| Large frame (A3+ size) | €20-30 | |
| **Total** | **€63-83** | Big screen, cheap |

### How to Find Your Controller Board
```
1. Remove screen from dead laptop
2. Find model number on back label (e.g., LP156WH4)
3. Search eBay: "LP156WH4 LCD controller board"
4. Buy matching board (~€15-25)
5. Connect: HDMI in → controller → screen ribbon cable
6. Now you have a cheap 15.6" HDMI display
```

---

## OPTION 5: Commercial Digital Frame + Hack (Easiest Sell)

### Use a Frameo WiFi Digital Frame
- **Frameo 10.1" WiFi Frame** — ~€70-90 on Amazon
- Designed for photos BUT supports 15-second video clips
- WiFi enabled — send new content from phone
- **Hack:** Some models support longer videos via SD card
- **Sell as-is:** Preload with your drone clips, mark up to €149

### Use a Nixplay or Aura Frame
- **Nixplay 10.1" Smart Frame** — €130-170
- Supports video playback (up to 1 min clips on some models)
- WiFi, app-controlled
- Premium look, metal/wood frames
- **Sell as premium bundle:** Frame + curated Kerry scenes + Vanbient audio download

---

## OPTION 6: The Web App Frame (Most Scalable)

### Concept
Instead of preloading video, the frame runs a web app that streams from your server (or a CDN). This means:
- Update scenes without touching the frame
- Seasonal content (Christmas in Kerry, summer vibes)
- Multiple frames can show different content
- Analytics on what scenes people watch

### Build It Into Your Django App
```python
# Add to urls.py
path('frame-player/', views.frame_player, name='frame-player'),
path('frame-player/<int:scene_id>/', views.frame_player, name='frame-player-scene'),

# views.py
def frame_player(request, scene_id=None):
    """Full-screen video player for Living Frame devices."""
    scenes = [...]  # Your scene list
    return render(request, 'frame_player.html', {
        'scenes': scenes,
        'current': scene_id or 0,
    })
```

Then point any device (tablet, Pi, smart TV) to:
`http://kerryfromabove.ie/frame-player/`

---

## COMPARISON TABLE

| | Fire Tablet | Pi Zero 2W | Pi 4 | Android Stick | Laptop Screen | Commercial Frame |
|---|---|---|---|---|---|---|
| **Cost** | €60-100 | €93-133 | €135-225 | €98-138 | €63-83 | €130-250 |
| **Build Time** | 30 min | 2-3 hours | 2-3 hours | 1 hour | 3-4 hours | 15 min |
| **Screen Quality** | Good (720p-1080p) | Good (1280x800) | Great (1080p-4K) | Great (1080p) | Great (1080p) | Good |
| **Audio** | Built-in | Need speaker | Need speaker | Need speaker | Need speaker | Some have it |
| **Touch** | Yes | Optional | Optional | No | No | Some |
| **WiFi Update** | Yes | Yes | Yes | Yes | Yes | Some |
| **Thickness** | 10mm + frame | 5mm + frame | 5mm + frame | 3mm + frame | 5mm + frame | 25-35mm |
| **Battery Option** | Built-in (4-8h) | Need power bank | Need power bank | No | No | Some |
| **Sell Quality** | Medium | High | High | High | High | Premium |
| **Scalability** | Easy | Medium | Medium | Easy | Hard | Easy |
| **Best For** | Prototype / Budget | Selling / Pro | Premium / 4K | Slim / Simple | Big & Cheap | Gift market |

---

## MY RECOMMENDATION: Start Here

### Week 1: Prove the Concept (Fire Tablet)
1. Buy a Fire HD 8 off DoneDeal (€25-35)
2. Build frame prototype in 30 minutes
3. Film it for website content
4. Show to 3 people — get reactions
5. Cost: ~€50

### Week 2-3: Build the Real Thing (Pi Zero 2 W)
1. Order parts (~€100)
2. Build and configure
3. Create 3-5 seamless video loops from your drone footage
4. Record Vanbient audio at each location
5. Photograph the finished product professionally
6. Cost: ~€100

### Week 4: Sell It
1. Put on website with professional photos
2. Post in Kerry Facebook groups
3. Contact 5 Airbnb hosts in Dingle/Killarney
4. One sale at €149 = nearly covers both prototypes

---

## VANBIENT AUDIO RECORDING CHECKLIST

For each Living Frame scene, record matching ambient audio:

| Scene | Location | Target Sound |
|-------|----------|-------------|
| Rossbeigh Waves | Rossbeigh Beach | Waves, wind, distant gulls |
| Gap of Dunloe | Gap of Dunloe | River, wind through valley, sheep |
| Cromane Sunset | Cromane Pier | Gentle waves, estuary birds |
| Dingle Bay | Dingle harbour | Harbour water, boats, gulls |
| Killorglin Snow | Killorglin town | Silence, light wind, crunching |
| Caher Mountain | Caher Pass | Mountain wind, nothing else |
| Atlantic Storm | Any Atlantic coast | Heavy waves, strong wind |
| Beach at Dingle | Inch or Wine Strand | Sand, waves, curlew calls |

**Equipment you already have:**
- Zoom H6E (your Vanbient recorder)
- DJI Mini 3 Pro for the video

**Process:**
1. Fly drone, record 2-3 min continuous shot
2. While flying (or just before/after), record 5 min ambient audio at same spot
3. In post: create seamless video loop + trim audio to match
4. Done — matched video + audio pair

---

## ADVANCED IDEAS

### Living Frame Subscription
- €5/month — new scene every month
- Frames auto-update via WiFi
- Seasonal content (Christmas Kerry, summer, autumn colours)
- "Scene of the month" email to customers

### Living Frame + Smart Home
- If frame has WiFi: control via Home Assistant
- Schedule on/off times
- Dim at night
- Change scene based on weather (show storms when it's stormy outside)
- Voice control: "Alexa, show me Rossbeigh" (if using Alexa-compatible frame)

### Limited Edition Frames
- Number each frame (e.g., "Rossbeigh Waves #007 of 50")
- Certificate of authenticity
- Signed by you
- Premium pricing: €349+

### Frame as Gift
- Gift box packaging
- "A piece of Kerry on your wall"
- Perfect for emigrants/diaspora who miss Kerry
- Christmas market potential

---

---

## OPTION 7: Dedicated MP4 Player Board (SIMPLEST — Best for V1 Product)

### Why This Is Actually the Best Option
A Pi Zero is a full Linux computer. You don't need a computer to loop a video. You need a video looper. These boards exist — they cost €8-12, they're the size of a postage stamp, and they do literally one thing: play MP4s from an SD card on loop via HDMI. No OS, no boot time, no crashes, no updates. Power on → video plays.

### Hardware
| Part | Price | Source |
|------|-------|--------|
| MP4 Player Board (1080p, HDMI, SD) | €8-12 | AliExpress: search "1080P media player board HDMI SD loop" |
| 8" IPS Display + Driver Board | €35-50 | AliExpress: search "8 inch IPS LCD HDMI driver board" |
| 3W Mini Speaker (3.5mm or solder) | €3-5 | AliExpress / Amazon |
| Simple toggle switch (for audio) | €1 | Any electronics supplier |
| 32GB microSD card | €8 | Amazon |
| USB-C breakout / power cable | €3 | AliExpress |
| Frame (IKEA SANNAHED or custom) | €10-20 | IKEA / craft shop |
| **TOTAL** | **€68-99** | |

### How It Works
```
1. Write seamless loop MP4 to SD card
2. Insert SD into MP4 player board
3. Connect HDMI cable to display driver board
4. Connect speaker to audio out (or display's speaker)
5. Toggle switch in speaker wire (sound on/off)
6. Power everything from single USB-C input (5V)
7. Mount in frame

That's it. No code. No configuration. No SSH.
Power on = video plays = forever.
```

### Key Search Terms (AliExpress)
- "1080P HD media player board HDMI auto play loop SD card" (~€8-12)
- "universal LCD controller board HDMI" + your display's panel model
- "8 inch 1280x800 IPS LCD panel" (~€20-30 for panel only)
- "LCD controller board 1280x800 HDMI" (~€10-15 for driver)
- OR just buy a complete "8 inch HDMI portable monitor" (~€40-55, easiest)

### Advantages Over Pi
- **Instant on** — no 15-30 second boot
- **No OS to crash** — firmware only
- **Under 1W total draw** — the board itself is ~0.3W
- **No SD card corruption** — read-only, no writes
- **No software updates ever** — it just works
- **Smaller** — 50×35mm vs 65×30mm for Pi Zero

### Build Tips
- The "portable monitor" route is easiest: buy a complete 8" USB-C powered HDMI monitor (~€45-55), gut it from its case, mount the panel in your oak frame
- The MP4 board has HDMI + composite + VGA out — HDMI is what you want
- Most boards auto-loop all files on the SD card in alphabetical order
- For single scene: put one file on the card
- For multiple scenes: put multiple files, they'll cycle
- Audio: most boards have a 3.5mm audio jack. Wire that to a small speaker. Put a physical toggle switch in the wire for on/off. Dead simple.

---

## OPTION 8: ESP32-S3 with Built-In Display (Smallest & Cheapest)

For a small desk/bedside version. Not wall-sized, but adorable.

### Hardware
| Part | Price | Source |
|------|-------|--------|
| LilyGO T-Display S3 (1.9" LCD) | €12-15 | AliExpress |
| OR Waveshare ESP32-S3 3.5" Touch | €18-22 | AliExpress |
| OR CrowPanel ESP32 5" or 7" | €25-40 | AliExpress |
| Small speaker (PAM8403 amp + driver) | €3 | AliExpress |
| 3D-printed or wooden mini frame | €5-10 | DIY |
| SD card module | €2 | AliExpress |
| **TOTAL** | **€25-60** | |

### How It Works
- ESP32-S3 has built-in screen + WiFi
- Plays MJPEG video from SD card (not MP4 — needs conversion)
- WiFi: push new scenes over the air
- GPIO: physical buttons for sound/scene
- Could run a mini web server for configuration
- Ultra low power — entire thing runs on USB phone charger

### Converting Video for ESP32
```bash
# Convert MP4 to MJPEG for ESP32 playback
ffmpeg -i seamless_loop.mp4 \
  -vf "scale=480:320" \
  -q:v 5 -r 24 \
  -c:v mjpeg \
  scene_rossbeigh.avi

# For audio: convert to WAV (ESP32 plays WAV natively)
ffmpeg -i vanbient_waves.mp3 \
  -ar 16000 -ac 1 -sample_fmt s16 \
  scene_rossbeigh.wav
```

### Best For
- Desk/bedside/shelf display
- Gift product (cute, small, cheap)
- Kids' rooms
- Prototype to show people

---

*Written for Shane Whelan / Kerry From Above. The living frame combines your three skills: drone flying, ambient audio recording (Vanbient), and tech building. Nobody else in Ireland is doing this. First mover advantage is real.*
