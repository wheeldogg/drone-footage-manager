# Living Frame — Build Guide

## The Concept
A wall-mounted frame with a screen inside, seamlessly looping drone footage of Kerry with optional ambient audio (Vanbient). Not a TV, not a digital photo frame — a piece of living art.

## Architecture Options (Pick One)

### Option A: Raspberry Pi Zero 2 W (Recommended for V1)
**Best for: First prototype, cheapest, most control**

| Component | Cost (approx) | Where |
|-----------|---------------|-------|
| Raspberry Pi Zero 2 W | €18 | ThePiHut / Amazon |
| 8" IPS Display (HDMI, 1280x800) | €35-50 | AliExpress / Amazon |
| Micro HDMI to HDMI adapter | €5 | Amazon |
| 32GB micro SD card | €8 | Amazon |
| Mini speaker (3W, USB or 3.5mm) | €8-12 | Amazon |
| USB-C power supply (5V 3A) | €10 | Amazon |
| Physical button (GPIO toggle) | €2 | Amazon |
| Deep picture frame (shadow box, 8x10") | €15-25 | IKEA (RIBBA/SANNAHED) or local |
| **TOTAL** | **~€100-130** |

**How it works:**
1. Pi boots into `pi_video_looper` (Adafruit's open source project)
2. Plays H.264 .mp4 files from SD card in seamless loop
3. GPIO button toggles audio on/off
4. Optional: second button cycles through scenes
5. Video plays forward then reverses for truly seamless ocean loops
6. USB-C cable runs discreetly out the back

**Software stack:**
- Raspberry Pi OS Lite (no desktop)
- `pi_video_looper` from Adafruit (github.com/adafruit/pi_video_looper)
- OR `vlc --loop --fullscreen` in a systemd service
- GPIO python script for button control
- Auto-boot, no login screen, black background

### Option B: Old iPad Mini / Fire Tablet (Quickest Prototype)
**Best for: Testing the concept NOW with zero soldering**

| Component | Cost | Where |
|-----------|------|-------|
| Used iPad Mini 2/3 or Fire HD 8 | €30-50 | DoneDeal / eBay |
| Deep picture frame | €15-25 | IKEA |
| USB cable (always plugged in) | €5 | Have one |
| **TOTAL** | **~€50-80** |

**How it works:**
1. Load video onto tablet
2. Use VLC app (loop mode) or native video player
3. Enable Guided Access / kiosk mode (iOS) or Fully Kiosk Browser (Android/Fire)
4. Mount in frame, USB cable out back
5. Sound plays through tablet speaker

**Pros:** Fastest to prototype, touchscreen to switch scenes
**Cons:** Battery degrades when always plugged in, thicker form factor, no physical button

### Option C: Dedicated Android Media Player Stick
**Best for: Slim profile, reliable, plug and forget**

| Component | Cost | Where |
|-----------|------|-------|
| Android TV stick (X96S or similar) | €30-40 | AliExpress |
| 8-10" IPS HDMI display (thin) | €40-60 | AliExpress |
| Small USB speaker | €10 | Amazon |
| Frame | €15-25 | IKEA |
| **TOTAL** | **~€95-135** |

**Software:** Fully Kiosk Browser + local web page that loops video

---

## Build Steps (Option A — Pi Zero 2 W)

### 1. Prepare the Pi
```bash
# Flash Raspberry Pi OS Lite to SD card
# Use Raspberry Pi Imager, enable SSH + WiFi

# SSH in and install video looper
sudo apt-get update
sudo apt-get install -y git python3 python3-pip omxplayer
git clone https://github.com/adafruit/pi_video_looper.git
cd pi_video_looper
sudo ./install.sh
```

### 2. Configure Video Looper
```ini
# /boot/video_looper.ini
[video_looper]
model = directory
# Play videos from /home/pi/videos/
[directory]
path = /home/pi/videos
[omxplayer]
# Seamless loop
sound = hdmi
```

### 3. Prepare Your Videos
```bash
# On your Mac — create seamless forward+reverse loop
ffmpeg -i drone_clip.mp4 \
  -filter_complex "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0" \
  -c:v libx264 -preset slow -crf 18 \
  seamless_loop.mp4

# Scale to display resolution if needed
ffmpeg -i seamless_loop.mp4 \
  -vf scale=1280:800 -c:v libx264 -preset slow \
  final_loop.mp4
```

### 4. Audio Toggle Button (GPIO)
```python
#!/usr/bin/env python3
# /home/pi/sound_toggle.py
import RPi.GPIO as GPIO
import subprocess
import time

BUTTON_PIN = 17  # GPIO 17
sound_on = False

GPIO.setmode(GPIO.BCM)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)

def toggle_sound(channel):
    global sound_on
    sound_on = not sound_on
    if sound_on:
        # Play Vanbient audio loop
        subprocess.Popen(['omxplayer', '--loop', '--no-osd', 
                         '/home/pi/audio/vanbient.mp3'])
    else:
        subprocess.call(['killall', 'omxplayer.bin'])

GPIO.add_event_detect(BUTTON_PIN, GPIO.FALLING, 
                      callback=toggle_sound, bouncetime=500)

while True:
    time.sleep(1)
```

### 5. Scene Switcher Button (Optional)
```python
# Second button on GPIO 27 to cycle through scenes
SCENE_PIN = 27
scenes = ['rossbeigh_waves.mp4', 'gap_of_dunloe.mp4', 'cromane_sunset.mp4']
current_scene = 0

def next_scene(channel):
    global current_scene
    current_scene = (current_scene + 1) % len(scenes)
    # Restart video looper with new scene
    # ... (kill current, start new)
```

### 6. Frame Assembly
1. Remove glass from frame (or keep if display is protected)
2. Mount display panel face-up where the photo would go
3. Pi Zero sits behind the display (it's tiny — 65x30mm)
4. Route USB-C power cable out bottom of frame
5. Mini speaker behind the display or in frame edge
6. Button(s) mounted in frame edge (drill small hole)
7. Use foam/cardboard spacers to hold everything snug

---

## Battery Considerations

**Honest truth:** Battery-powered video playback burns through battery fast.

| Setup | Battery Life |
|-------|-------------|
| Pi Zero 2W + 8" display | ~2-3 hours on 10,000mAh |
| Pi Zero 2W + display + speaker | ~1.5-2 hours |
| iPad Mini (used) | ~4-5 hours |
| Fire HD 8 | ~6-8 hours video |

**Recommendation for V1:** Just use USB-C power. Run the cable cleanly out the back/bottom of the frame. For wall mounts, run it behind the wall like a TV. Nobody expects a picture frame to be battery-powered.

**If you really want battery:** A 20,000mAh power bank (~€25) behind the frame gives you a solid day. Charge overnight.

---

## Making It Sellable

### Bill of Materials (per unit, at scale)
| Component | Unit Cost (10+) |
|-----------|----------------|
| Pi Zero 2 W | €15 |
| 8" IPS display + driver | €30 |
| Speaker | €5 |
| SD card + cables | €10 |
| Frame + assembly materials | €15 |
| Button + wiring | €3 |
| **Total hardware** | **~€78** |

### Pricing
| Product | Hardware Cost | Sell Price | Margin |
|---------|-------------|-----------|--------|
| Small Frame (8") | ~€80 | €149 | €69 (46%) |
| Large Frame (13") | ~€110 | €249 | €139 (56%) |
| Digital Only | €0 | €15 | €15 (100%) |
| Custom (shoot + build) | ~€80 + time | €300-500+ | varies |

### Premium Touches (Worth the Extra)
- Engraved scene name on frame edge
- Certificate of authenticity with photo number
- QR code on back links to scene info on website
- Gift box packaging
- "Made in Kerry" branding

---

## Video Production Pipeline

### Creating Seamless Loops from Drone Footage
1. **Shoot:** 2-3 min continuous shot, minimal camera movement (or slow pan)
2. **Select:** Pick the smoothest 30-60 second segment
3. **Loop prep:** 
   - Forward + reverse creates perfect ping-pong loop
   - For ocean waves: find a natural loop point (wave cycle)
   - For clouds: slow footage loops well with crossfade
4. **Export:** H.264, 1080p (Pi can handle this easily), 30fps
5. **Audio:** Record ambient audio on-site with Zoom H6E (Vanbient setup)

### FFmpeg Commands
```bash
# Forward+reverse seamless loop (best for waves)
ffmpeg -i clip.mp4 \
  -filter_complex "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0" \
  -c:v libx264 -preset slow -crf 18 loop.mp4

# Crossfade loop (best for clouds/pans)
ffmpeg -i clip.mp4 \
  -filter_complex "
    [0:v]split[main][fade];
    [fade]trim=start=0:end=2,setpts=PTS-STARTPTS[fadein];
    [main]trim=start=2,setpts=PTS-STARTPTS[body];
    [body][fadein]xfade=transition=fade:duration=2:offset=28
  " -c:v libx264 loop.mp4

# Add ambient audio to video
ffmpeg -i loop.mp4 -i vanbient_waves.wav \
  -c:v copy -c:a aac -shortest final.mp4
```

---

## Prototype Plan (Do This Weekend)

### Saturday Morning: Quick & Dirty Prototype
1. Grab an old iPad/tablet (or buy a used Fire HD 8 for €30)
2. Transfer one of your drone videos to it
3. Set VLC to loop mode, fullscreen
4. Put it in an IKEA RIBBA deep frame (€10)
5. USB cable out the back
6. Play Vanbient audio from a small Bluetooth speaker behind it
7. **You now have a working Living Frame prototype**

### Saturday Afternoon: Refinement
1. Create a proper forward+reverse seamless loop with ffmpeg
2. Try different scenes, see what looks best
3. Record the whole thing on your phone for the website
4. Take photos for the product page

### Next Week: Pi Version
1. Order Pi Zero 2 W + 8" HDMI display
2. Flash, configure, test
3. Add button for sound toggle
4. Build proper frame assembly
5. You now have the real product

---

## Ideas for the Website

- **Video preview** on the Living Frames page (GIF or short clip showing the concept)
- **Scene selector** where customers pick which scene they want
- **Sound samples** — embed Vanbient audio clips so people can preview
- **"Build Your Own" blog post** — drives traffic, establishes authority
- **Airbnb package page** — "Kit out your rental with 3 Living Frames" bundle

---

*This is a genuinely unique product. Nobody in Kerry is doing this. The combination of drone footage + ambient audio + physical frame is novel enough to get press coverage (Kerry's Eye, Radio Kerry, etc.)*
