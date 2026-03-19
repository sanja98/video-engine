# =========================================================
# ⚡ ULTIMATE KBC STUDIO (DRIVE-LINKED & AUTO-SAVE)
# =========================================================
import os
import warnings

# Import refactored logic
from renderer import create_beep
from assembler import assemble_video

# 1. SETUP: INSTALLATION & DRIVE MOUNT
print("⏳ Phase 1: Installing Studio Tools & Mounting Drive...")
warnings.filterwarnings("ignore")

try:
    from google.colab import drive
    if not os.path.exists('/content/drive'):
        try:
            drive.mount('/content/drive')
        except Exception as e:
            print(f"Warning: Could not mount drive. Error: {e}")
except ImportError:
    print("Warning: google.colab not found, skipping drive mount.")

# 2. CONFIGURATION: FOLDERS & SFX
TEMP_DIR = os.environ.get("MCQ_TEMP_DIR", "/content/mcq_temp")
SFX_DIR = os.path.join(TEMP_DIR, "sfx")
for f in ['images', 'audio', 'output', 'sfx']: 
    os.makedirs(os.path.join(TEMP_DIR, f), exist_ok=True)

print("🎵 Phase 2: Generating Crystal Clear Sound Effects...")
create_beep(800, 0.1, f"{SFX_DIR}/tick.wav") # Timer Tick
create_beep(1000, 0.6, f"{SFX_DIR}/ding.wav", decay=True) # Answer Ding

# 3. MAIN RENDER LOOP (DRIVE INPUT)
if __name__ == "__main__":
    print("\n🎬 READY FOR BATCH RENDER...")
    json_path = input("📄 Enter Drive JSON Path (e.g. /content/drive/MyDrive/questions.json): ").strip()
    vid_format = input("📺 Format (1 for Shorts, 2 for Long): ").strip() or "1"
    header_text = input("📝 Header Name: ").strip() or "GK CHALLENGE"
    output_name = input("💾 Output File Name: ").strip() or "Final_Batch_Video"

    assemble_video(json_path, vid_format, header_text, output_name, TEMP_DIR, SFX_DIR)
