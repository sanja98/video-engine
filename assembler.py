import os
import json
import moviepy.editor as mp
from renderer import draw_frame, generate_pro_audio

def assemble_video(json_path, vid_format, header_text, output_name, temp_dir, sfx_dir):
    with open(json_path, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    final_clips = []
    tick_audio = mp.AudioFileClip(f"{sfx_dir}/tick.wav")
    ding_audio = mp.AudioFileClip(f"{sfx_dir}/ding.wav")

    for idx, item in enumerate(test_data, 1):
        print(f"⏳ Rendering Question {idx}/{len(test_data)}...")
        q, opts, ans, exp = item['question'], item['options'], item['answer'], item.get('explanation')

        # Question Part
        q_aud = f"{temp_dir}/audio/q{idx}.mp3"
        generate_pro_audio(f"Question {idx}. {q}", q_aud)
        q_clip = mp.ImageClip(draw_frame(q, opts, vid_format=vid_format, header=header_text)).set_duration(mp.AudioFileClip(q_aud).duration).set_audio(mp.AudioFileClip(q_aud))
        final_clips.append(q_clip)

        # Timer Part
        for t in range(5, 0, -1):
            final_clips.append(mp.ImageClip(draw_frame(q, opts, timer=t, vid_format=vid_format, header=header_text)).set_duration(1.0).set_audio(tick_audio))

        # Answer Part
        a_aud = f"{temp_dir}/audio/a{idx}.mp3"
        generate_pro_audio(f"The correct answer is {opts[ans]}.", a_aud)
        ans_audio = mp.AudioFileClip(a_aud)
        combined_audio = mp.CompositeAudioClip([ding_audio, ans_audio.set_start(0.3)])
        a_clip = mp.ImageClip(draw_frame(q, opts, ans=ans, vid_format=vid_format, header=header_text)).set_duration(ans_audio.duration + 0.5).set_audio(combined_audio)
        final_clips.append(a_clip)

        # Explanation Part
        if exp:
            e_aud = f"{temp_dir}/audio/e{idx}.mp3"
            generate_pro_audio(exp, e_aud)
            e_clip = mp.ImageClip(draw_frame(q, opts, ans=ans, explanation=exp, vid_format=vid_format, header=header_text)).set_duration(mp.AudioFileClip(e_aud).duration + 1).set_audio(mp.AudioFileClip(e_aud))
            final_clips.append(e_clip)

    print("\n🚀 FINAL ASSEMBLY & SAVING TO DRIVE...")
    video = mp.concatenate_videoclips(final_clips, method="compose")

    # Use environment variable to allow local testing
    output_dir = os.environ.get("MCQ_OUTPUT_DIR", "/content/drive/MyDrive/MCQ_Studio/output")
    drive_save_path = os.path.join(output_dir, f"{output_name}.mp4")
    os.makedirs(output_dir, exist_ok=True)

    video.write_videofile(drive_save_path, fps=24, codec="libx264", audio_codec="aac")

    print(f"\n✅ SUCCESS! 50+ Questions rendered. Saved at: {drive_save_path}")
