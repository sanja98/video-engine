import os
import subprocess
import textwrap
import warnings
import numpy as np
from scipy.io.wavfile import write
from pydub import AudioSegment
from PIL import Image, ImageDraw, ImageFont

def create_beep(freq, duration, filename, decay=False):
    sr = 44100
    t = np.linspace(0, duration, int(sr * duration), False)
    wave = np.sin(freq * 2 * np.pi * t)
    if decay: wave = wave * np.exp(-5 * t)
    write(filename, sr, (wave * 32767).astype(np.int16))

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

def draw_frame(q, opts, timer=None, ans=None, explanation=None, vid_format='1', header="GK"):
    W, H = (1920, 1080) if vid_format == '2' else (1080, 1920)
    img = Image.new('RGB', (W, H), color=(15, 23, 42))
    draw = ImageDraw.Draw(img)

    # Download NotoSans-Regular.ttf if not present
    font_path = "NotoSans-Regular.ttf"
    if not os.path.exists(font_path):
        import urllib.request
        try:
            url = "https://github.com/googlefonts/noto-fonts/raw/main/hinted/ttf/NotoSans/NotoSans-Regular.ttf"
            urllib.request.urlretrieve(url, font_path)
        except Exception as e:
            warnings.warn(f"Failed to download NotoSans-Regular.ttf: {e}")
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
        try:
            timer_font = ImageFont.truetype(font_path, 95)
        except:
            timer_font = ImageFont.load_default()
        draw.text(timer_pos, str(timer), fill=(255, 255, 255), font=timer_font)

    if explanation:
        exp_text = f"NOTE: {explanation}"
        exp_wrap_w = wrap_w + 5
        exp_font_size = font_sm

        while exp_font_size > 10:
            try:
                exp_font = ImageFont.truetype(font_path, exp_font_size)
            except:
                exp_font = ImageFont.load_default()

            wrapped_exp = "\n".join(textwrap.wrap(exp_text, width=exp_wrap_w))

            # Calculate bounding box to check height
            if hasattr(draw, 'multiline_textbbox'):
                bbox = draw.multiline_textbbox(exp_pos, wrapped_exp, font=exp_font)
                text_height = bbox[3] - bbox[1]
            else:
                text_height = draw.textsize(wrapped_exp, font=exp_font)[1]

            # Check if text fits in the remaining vertical space with a 20px padding
            if exp_pos[1] + text_height <= H - 20:
                break

            # If it doesn't fit, reduce font size and increase wrapping width slightly
            exp_font_size -= 2
            exp_wrap_w += 2

        draw.text(exp_pos, wrapped_exp, fill=(255, 255, 100), font=exp_font)

    img.save("temp_frame.jpg")
    return "temp_frame.jpg"
