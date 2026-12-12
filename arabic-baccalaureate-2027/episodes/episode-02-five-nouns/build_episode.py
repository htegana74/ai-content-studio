from PIL import Image, ImageDraw, ImageFont
import glob, os, subprocess, json

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = sorted(glob.glob(os.path.join(BASE, 'images', '*.webp')))
OUT = os.path.join(BASE, 'scenes')
os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
FONT_B = '/usr/share/fonts/truetype/noto/NotoKufiArabic-Black.ttf'
FONT = '/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf'
LOGO_PATH = os.path.expanduser('~/workspace/goals/2027/files/brand/logo-ostaz-hussein-sayed-transparent.png')
LOGO = Image.open(LOGO_PATH).convert('RGBA')

cards = [
    (0, 'حلقة اليوم: الأسماء الخمسة', 'عيلة صغيرة ومميزة، هنفهمها من غير تعقيد'),
    (0, 'أب، أخ، حم، فو، ذو', 'فو يعني الفم، وذو بمعنى صاحب'),
    (1, 'واو للرفع، ألف للنصب، ياء للجر', 'علامات بالحروف نيابة عن الحركات'),
    (1, 'جاء أبوك، رأيت أباك، سلّمت على أبيك', 'الموقع يغيّر آخر الكلمة'),
    (2, 'شروط الإعراب بالحروف', 'مفردة، مكبّرة، مضافة لغير ياء المتكلم'),
    (2, 'شرطا فو وذو', 'فو بلا ميم، وذو بمعنى صاحب مضافة لاسم ظاهر'),
    (2, 'فخ الامتحان', 'أخي بحركة مقدّرة، وفم بالحركات العادية'),
    (3, 'طريقة إجابة الامتحان', 'الموقع، ثم الشروط، ثم اختيار العلامة'),
    (3, 'تحدي الحلقة', 'حضر أخو الباحث، ومررت بذي علم'),
    (3, 'واو، ألف، ياء بعد التأكد من الشروط', 'بكرة: الخلق جوهر الفضيلة'),
]
weights = [18, 20, 20, 26, 28, 22, 24, 32, 24, 20]
audio = os.path.join(BASE, 'episode-02-narration-egyptian.mp3')
probe = subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', audio])
duration = float(json.loads(probe)['format']['duration'])
durations = [w * duration / sum(weights) for w in weights]

def fit_font(text, path, start, max_width):
    size = start
    while size > 24:
        f = ImageFont.truetype(path, size)
        box = ImageDraw.Draw(Image.new('RGB', (10, 10))).textbbox((0, 0), text, font=f, direction='rtl', language='ar')
        if box[2] - box[0] <= max_width:
            return f
        size -= 4
    return ImageFont.truetype(path, size)

def make_segment(png, mp4, dur, idx):
    frames = max(1, int(dur * 30))
    if idx % 2:
        zoom = f"zoompan=z='min(zoom+0.00045,1.08)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps=30"
    else:
        zoom = f"zoompan=z='if(eq(on,1),1.08,max(zoom-0.00045,1.0))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1280x720:fps=30"
    subprocess.run(['ffmpeg', '-y', '-loop', '1', '-i', png, '-vf', f'scale=1920:1080,{zoom},format=yuv420p',
                    '-t', str(dur), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-r', '30', mp4],
                   check=True, capture_output=True)
    return mp4

def brand_card(filename, headline, subline):
    im = Image.new('RGBA', (W, H), (3, 38, 92, 255))
    d = ImageDraw.Draw(im)
    for x, y, r, c in [(120, 110, 70, (255, 209, 102, 55)), (1160, 90, 90, (0, 180, 200, 45)),
                       (1130, 630, 80, (255, 209, 102, 45)), (150, 640, 60, (0, 180, 200, 40))]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    logo = LOGO.resize((430, 430), Image.LANCZOS)
    im.alpha_composite(logo, ((W - 430) // 2, 42))
    tf = fit_font(headline, FONT_B, 54, 1120)
    sf = fit_font(subline, FONT, 36, 1120)
    d = ImageDraw.Draw(im)
    d.text((W // 2, 548), headline, font=tf, fill=(255, 224, 130, 255), anchor='mm', direction='rtl', language='ar')
    d.text((W // 2, 625), subline, font=sf, fill='white', anchor='mm', direction='rtl', language='ar')
    path = os.path.join(OUT, filename)
    im.convert('RGB').save(path)
    return path

scene_files = []
intro_png = brand_card('card-00-intro.png', 'عربي البكالوريا 2027', 'مع الأستاذ حسين سيد، نفهم ونستمتع كل يوم')
scene_files.append(make_segment(intro_png, os.path.join(OUT, 'segment-00-intro.mp4'), 3.0, 1))
for idx, ((img_idx, title, sub), dur) in enumerate(zip(cards, durations), 1):
    im = Image.open(IMG[img_idx]).convert('RGB').resize((W, H), Image.LANCZOS)
    overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    d.rounded_rectangle((36, 28, 330, 82), radius=27, fill=(0, 92, 105, 220))
    badge = 'الحلقة ٢ - تانية بكالوريا'
    bf = fit_font(badge, FONT, 30, 270)
    d.text((183, 55), badge, font=bf, fill='white', anchor='mm', direction='rtl', language='ar')
    d.rounded_rectangle((54, 500, 1226, 682), radius=34, fill=(4, 47, 61, 225), outline=(255, 209, 102, 255), width=4)
    tf = fit_font(title, FONT_B, 58, 1080)
    sf = fit_font(sub, FONT, 38, 1080)
    d.text((W // 2, 562), title, font=tf, fill=(255, 224, 130, 255), anchor='mm', direction='rtl', language='ar')
    d.text((W // 2, 632), sub, font=sf, fill='white', anchor='mm', direction='rtl', language='ar')
    im = Image.alpha_composite(im.convert('RGBA'), overlay)
    logo_small = LOGO.resize((132, 132), Image.LANCZOS)
    im.alpha_composite(logo_small, (W - 156, 18))
    png = os.path.join(OUT, f'card-{idx:02d}.png')
    im.convert('RGB').save(png)
    scene_files.append(make_segment(png, os.path.join(OUT, f'segment-{idx:02d}.mp4'), dur, idx))
    print(idx, title, round(dur, 2))

outro_png = brand_card('card-99-outro.png', 'أحسنتم يا أبطال', 'استنونا بكرة في حلقة جديدة مع الأستاذ حسين سيد')
scene_files.append(make_segment(outro_png, os.path.join(OUT, 'segment-99-outro.mp4'), 3.5, 2))

concat = os.path.join(OUT, 'concat.txt')
with open(concat, 'w') as f:
    for p in scene_files:
        f.write(f"file '{p}'\n")
silent = os.path.join(OUT, 'silent.mp4')
subprocess.run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat, '-c', 'copy', silent],
               check=True, capture_output=True)
final = os.path.join(BASE, 'episode-02-five-nouns.mp4')
total = duration + 6.5
subprocess.run(['ffmpeg', '-y', '-i', silent, '-i', audio,
                '-filter_complex', '[1:a]adelay=3000:all=1,apad[a]',
                '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k',
                '-t', str(total), '-movflags', '+faststart', final],
               check=True, capture_output=True)
print(final, total)
