# يبني الفيديو كامل بأمر واحد، يشتغل على Windows و Mac و Linux و Google Colab
# الاستخدام:  python run.py
import os, subprocess, sys

def run(*cmd):
    print('>', ' '.join(cmd)); subprocess.run(cmd, check=True)

py = sys.executable
os.makedirs('out', exist_ok=True)
run(py, 'make_video.py', 'timeline')
for i in range(11):
    run(py, 'make_video.py', 'scene', str(i))
run(py, 'make_srt.py')
run(py, 'make_intro.py', 'out/intro.mp4')

os.chdir('out')
with open('list.txt', 'w') as f:
    f.write("file 'intro.mp4'\n")
    for i in range(11):
        f.write(f"file 's{i:02d}.mp4'\n")
run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'v.mp4')
dur = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'v.mp4'],
                     capture_output=True, text=True).stdout.strip()
run(py, '../make_music.py', dur)
run('ffmpeg', '-y', '-loglevel', 'error', '-i', 'v.mp4', '-i', 'music.wav', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', 'YOLO drones explainer.mp4')
print('\nتم! الفيديو هنا: out/YOLO drones explainer.mp4')
