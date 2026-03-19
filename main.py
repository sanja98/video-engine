# =========================================================
# ⚡ ULTIMATE KBC STUDIO (DRIVE-LINKED & AUTO-SAVE)
# =========================================================
import os, json, subprocess, textwrap, warnings, torch
import numpy as np
from scipy.io.wavfile import write
from google.colab import drive

# 1. SETUP: INSTALLATION & DRIVE MOUNT
print("⏳ Phase 1: Installing Studio Tools & Mounting Drive...")
!pip install -q moviepy==1.0.3 edge-tts pydub
from pydub import AudioSegment
import moviepy.editor as mp
from PIL import Image, ImageDraw, ImageFont
warnings.filterwarnings("ignore")

if not os.path.exists('/content/drive'):
    drive.mount('/content/drive')

# 2. CONFIGURATION: FOLDERS & SFX
TEMP_DIR = "/content/mcq_temp"
SFX_DIR = "/content/mcq_temp/sfx"
for f in ['images', 'audio', 'output', 'sfx']: 
    os.makedirs(f"{TEMP_DIR}/{f}", exist_ok=True)

print("🎵 Phase 2: Generating Crystal Clear Sound Effects...")
def create_beep(freq, duration, filename, decay=False):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)
    wave = np.sin(freq * 2 * np.pi * t)
    if decay: wave = wave * np.exp(-5 * t)
    write(filename, sr, (wave * 32767).astype(np.int16))

create_beep(800, 0.1, f"{SFX_DIR}/tick.wav") # Timer Tick
create_beep(1000, 0.6, f"{SFX_DIR}/ding.wav", decay=True) # Answer Ding

# 3. AUDIO ENGINE: PRO MALE VOICE (NO HORROR)
def generate_pro_audio(text, filename):
    temp_mp3 = "temp_raw.mp3"
    # 'Prabhat' is a high-quality Indian male voice
    subprocess.run(['python', '-m', 'edge_tts', '--voice', 'en-IN-PrabhatNeural', '--text', text, '--write-media', temp_mp3])
    
    if os.path.exists(temp_mp3):
        sound = AudioSegment.from_file(temp_mp3)
        # Pitch adjusted to 0.94 for a professional deep voice (Deep but clear)
        new_sample_rate = int(sound.frame_rate * 0.94) 
        deep_sound = sound._spawn(sound.raw_data, overrides={'frame_rate': new_sample_rate})
        deep_sound.set_frame_rate(44100).normalize().export(filename, format="mp3") 
        os.remove(temp_mp3)

# 4. VISUAL ENGINE: DYNAMIC LAYOUT
def draw_frame(q, opts, timer=None, ans=None, explanation=None, vid_format='1', header="GK"):
    W, H = (1920, 1080) if vid_format == '2' else (1080, 1920)
    img = Image.new('RGB', (W, H), color=(15, 23, 42))
    draw = ImageDraw.Draw(img)
    font_path = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

    if vid_format == '2': # 16:9 Long Video
        wrap_w, font_main, font_sm = 65, 50, 40
        head_rect, head_pos = [0, 0, 1920, 100], (800, 25)
        q_pos, opt_start, opt_step, box_w = (100, 150), 380, 110, 1500
        timer_rect, timer_pos = [1600, 450, 1800, 650], (1665, 505)
        exp_pos = (100, 850)
    else: # 9:16 Shorts
        wrap_w, font_main, font_sm = 32, 60, 45
        head_rect, head_pos = [0, 0, 1080, 120], (300, 35)
        q_pos, opt_start, opt_step, box_w = (80, 250), 650, 135, 1000
        timer_rect, timer_pos = [440, 1350, 640, 1550], (515, 1400)
        exp_pos = (80, 1650)

    try:
        f_m = ImageFont.truetype(font_path, font_main)
        f_s = ImageFont.truetype(font_path, font_sm)
    except:
        f_m = ImageFont.load_default(); f_s = ImageFont.load_default()

    # Header & Question
    draw.rectangle(head_rect, fill=(100, 255, 218))
    draw.text(head_pos, f"--- {header} ---", fill=(15, 23, 42), font=f_m)
    wrapped_q = "\n".join(textwrap.wrap(q, width=wrap_w))
    draw.text(q_pos, wrapped_q, fill=(255, 255, 255), font=f_m)

    # Options Drawing
    y_pos = opt_start
    for k, v in opts.items():
        box_color, text_color = ((46, 204, 113), (15, 23, 42)) if (ans is not None and k == ans) else ((51, 65, 85), (255, 255, 255))
        draw.rectangle([q_pos[0], y_pos, box_w, y_pos + 85], fill=box_color, outline=(100, 255, 218), width=3)
        draw.text((q_pos[0] + 25, y_pos + 18), f"{k}) {v}", fill=text_color, font=f_s)
        y_pos += opt_step

    # Timer & Explanation
    if timer is not None:
        draw.ellipse(timer_rect, outline=(255, 80, 80), width=15)
        draw.text(timer_pos, str(timer), fill=(255, 255, 255), font=ImageFont.truetype(font_path, 95))
    if explanation:
        wrapped_exp = "\n".join(textwrap.wrap(f"NOTE: {explanation}", width=wrap_w + 5))
        draw.text(exp_pos, wrapped_exp, fill=(255, 255, 100), font=f_s)

    img.save("temp_frame.jpg")
    return "temp_frame.jpg"

# 5. MAIN RENDER LOOP (DRIVE INPUT)
print("\n🎬 READY FOR BATCH RENDER...")
json_path = input("📄 Enter Drive JSON Path (e.g. /content/drive/MyDrive/questions.json): ").strip()
vid_format = input("📺 Format (1 for Shorts, 2 for Long): ").strip() or "1"
header_text = input("📝 Header Name: ").strip() or "GK CHALLENGE"
output_name = input("💾 Output File Name: ").strip() or "Final_Batch_Video"

with open(json_path, 'r', encoding='utf-8') as f: 
    test_data = json.load(f)

final_clips = []
tick_audio = mp.AudioFileClip(f"{SFX_DIR}/tick.wav")
ding_audio = mp.AudioFileClip(f"{SFX_DIR}/ding.wav")

for idx, item in enumerate(test_data, 1):
    print(f"⏳ Rendering Question {idx}/{len(test_data)}...")
    q, opts, ans, exp = item['question'], item['options'], item['answer'], item.get('explanation')
    
    # Question Part
    q_aud = f"{TEMP_DIR}/audio/q{idx}.mp3"
    generate_pro_audio(f"Question {idx}. {q}", q_aud)
    q_clip = mp.ImageClip(draw_frame(q, opts, vid_format=vid_format, header=header_text)).set_duration(mp.AudioFileClip(q_aud).duration).set_audio(mp.AudioFileClip(q_aud))
    final_clips.append(q_clip)

    # Timer Part
    for t in range(5, 0, -1):
        final_clips.append(mp.ImageClip(draw_frame(q, opts, timer=t, vid_format=vid_format, header=header_text)).set_duration(1.0).set_audio(tick_audio))

    # Answer Part
    a_aud = f"{TEMP_DIR}/audio/a{idx}.mp3"
    generate_pro_audio(f"The correct answer is {opts[ans]}.", a_aud)
    ans_audio = mp.AudioFileClip(a_aud)
    combined_audio = mp.CompositeAudioClip([ding_audio, ans_audio.set_start(0.3)])
    a_clip = mp.ImageClip(draw_frame(q, opts, ans=ans, vid_format=vid_format, header=header_text)).set_duration(ans_audio.duration + 0.5).set_audio(combined_audio)
    final_clips.append(a_clip)

    # Explanation Part
    if exp:
        e_aud = f"{TEMP_DIR}/audio/e{idx}.mp3"
        generate_pro_audio(exp, e_aud)
        e_clip = mp.ImageClip(draw_frame(q, opts, ans=ans, explanation=exp, vid_format=vid_format, header=header_text)).set_duration(mp.AudioFileClip(e_aud).duration + 1).set_audio(mp.AudioFileClip(e_aud))
        final_clips.append(e_clip)

print("\n🚀 FINAL ASSEMBLY & SAVING TO DRIVE...")
video = mp.concatenate_videoclips(final_clips, method="compose")
drive_save_path = f"/content/drive/MyDrive/MCQ_Studio/output/{output_name}.mp4"
os.makedirs("/content/drive/MyDrive/MCQ_Studio/output", exist_ok=True)
video.write_videofile(drive_save_path, fps=24, codec="libx264", audio_codec="aac")

print(f"\n✅ SUCCESS! 50+ Questions rendered. Saved at: {drive_save_path}")
  
