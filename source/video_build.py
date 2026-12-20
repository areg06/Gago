"""Տարբերակ 4-ի ռեդուկտորի հայերեն տեսադասի պատրաստում։

Պահանջվում են Pillow, PyMuPDF, piper-tts==1.8.0, FFmpeg (libass, libx264)
և ffprobe։ Գծագրերի տառատեսակը DejaVu Sans է, ենթագրերինը՝ Noto Sans Armenian։
Ներբեռնել hy_AM-gor-medium.onnx և .onnx.json ֆայլերը նույն պանակում՝
https://huggingface.co/davit312/piper-TTS-Armenian/tree/main/v3
python3 video_build.py --voice-model /path/to/hy_AM-gor-medium.onnx
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
import math
import multiprocessing
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import wave

from video_lesson import CHAPTERS, SCENES

ROOT = Path(__file__).resolve().parent.parent
TITLE = 'Շարժիչից մինչև թիակ․ ինչպես է աշխատում երկաստիճան ռեդուկտորը'
DRAW_FPS = 4
FPS = 12
FFMPEG = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y']


def timestamp(seconds, *, ass=False):
    scale = 100 if ass else 1000
    whole, fraction = divmod(round(seconds * scale), scale)
    hour, rest = divmod(whole, 3600)
    minute, second = divmod(rest, 60)
    if ass:
        return f'{hour}:{minute:02}:{second:02}.{fraction:02}'
    return f'{hour:02}:{minute:02}:{second:02}.{fraction:03}'


def phrases(speech):
    """Prefer sentence and clause boundaries so cues follow spoken pauses."""
    for sentence in re.split(r'(?<=[։.!])\s+', speech.strip()):
        if len(sentence) <= 100:
            yield sentence
            continue
        phrase = ''
        for clause in re.split(r'(?<=[,՝])\s+', sentence):
            together = f'{phrase} {clause}'.strip()
            if len(together) > 100 and phrase:
                yield phrase
                phrase = clause
            else:
                phrase = together
        if phrase:
            yield phrase


def balanced_parts(text, limit):
    if len(text) <= limit or ' ' not in text:
        return [text]
    spaces = [m.start() for m in re.finditer(' ', text)]
    cut = min(spaces, key=lambda pos: abs(2 * pos - len(text)))
    return balanced_parts(text[:cut], limit) + balanced_parts(text[cut + 1:], limit)


def narrate(model, cache, wav_path):
    from piper import PiperVoice
    from piper.config import SynthesisConfig

    settings = {'length_scale': 1.02, 'noise_scale': .55, 'noise_w_scale': .7}
    digest = sha256(model.read_bytes() + model.with_suffix('.onnx.json').read_bytes()
                    + json.dumps(settings, sort_keys=True).encode()).hexdigest()[:16]
    audio_cache = cache / digest
    audio_cache.mkdir(parents=True, exist_ok=True)
    voice = PiperVoice.load(str(model))
    config = SynthesisConfig(**settings)
    rate = voice.config.sample_rate
    result = []
    with wave.open(str(wav_path), 'wb') as track:
        track.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        for scene in SCENES:
            samples = round(.28 * rate)
            track.writeframesraw(bytes(2 * samples))
            captions = []
            for phrase in phrases(scene['speech']):
                pcm = audio_cache / (sha256(phrase.encode()).hexdigest() + '.pcm')
                if not pcm.exists():
                    raw = b''.join(chunk.audio_int16_bytes for chunk in voice.synthesize(phrase, syn_config=config))
                    if not raw:
                        raise ValueError(f'Բացակայում է խոսքը՝ {phrase}')
                    with tempfile.NamedTemporaryFile(dir=audio_cache, delete=False) as tmp:
                        tmp.write(raw)
                    Path(tmp.name).replace(pcm)
                raw = pcm.read_bytes()
                track.writeframesraw(raw)
                length = len(raw) // 2
                groups = balanced_parts(phrase, 95)
                weights = sum(map(len, groups))
                offset = 0
                for group in groups:
                    start = (samples + length * offset / weights) / rate
                    offset += len(group)
                    end = (samples + length * offset / weights) / rate
                    # Each cue fits on at most two lines on the drawing's caption strip.
                    if len(group) > 52:
                        spaces = [m.start() for m in re.finditer(' ', group)]
                        if spaces:
                            cut = min(spaces, key=lambda pos: abs(2 * pos - len(group)))
                            group = group[:cut] + '\n' + group[cut + 1:]
                    captions.append((start, end, group))
                pause = round(rate * (.18 if phrase[-1] in '։.!' else .08))
                track.writeframesraw(bytes(2 * pause))
                samples += length + pause
            ticks = math.ceil((samples / rate + .65) * DRAW_FPS)
            duration = ticks / DRAW_FPS
            track.writeframesraw(bytes(2 * (round(duration * rate) - samples)))
            result.append((duration, captions))
    return result


def write_ass(captions, path):
    # PlayRes is independent of the video dimensions. Keep both lines on the dark strip.
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1600
PlayResY: 900
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speech,Noto Sans Armenian,33,&H00FFFFFF,&H00FFFFFF,&H00332414,&H00332414,0,0,0,0,100,100,0,0,1,0,0,2,24,24,26,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for start, end, caption in captions:
        content = caption.replace('\n', r'\N')
        lines.append(f'Dialogue: 0,{timestamp(start, ass=True)},{timestamp(end, ass=True)},Speech,,0,0,0,,{content}\n')
    path.write_text(header + ''.join(lines), encoding='utf-8')


def render_clip(job):
    from video_draw import W, H, frame

    index, scene, duration, captions, work = job
    in_motion = scene['view'] in ('scheme','spur')
    input_fps = FPS if in_motion else DRAW_FPS
    ticks = round(duration * input_fps)
    ass_name = f'scene-{index}.ass'
    write_ass(captions, work / ass_name)
    # A simple local name also works when the temporary directory contains FFmpeg filter punctuation.
    cmd = FFMPEG + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(input_fps),
                    '-i', 'pipe:0', '-vf', f'fps={FPS},ass={ass_name}', '-frames:v', str(round(duration * FPS)),
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-threads', '2',
                    '-pix_fmt', 'yuv420p', f'scene-{index}.mp4']
    with subprocess.Popen(cmd, cwd=work, stdin=subprocess.PIPE) as encoder:
        try:
            previous = None
            for tick in range(ticks):
                fraction = tick / max(1, ticks - 1)
                # Keep the operating mechanism moving while its behavior is explained.
                # Construction diagrams hold their completed state for inspection.
                phase = fraction if in_motion else round(max(0, min(1, (fraction - .05) / .63)) * 40) / 40
                if phase != previous:
                    pixels = frame(scene, phase, index).tobytes()
                    previous = phase
                encoder.stdin.write(pixels)
        finally:
            encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f'Կոդավորման սխալ՝ {scene["title"]}')
    return scene['title']


def build(args):
    cache = args.cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    from video_draw import W, H, frame

    output = ROOT / 'video'
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache) as temp:
        work = Path(temp)
        audio = narrate(args.voice_model, cache, work / 'lesson.wav')
        jobs = [(i, scene, *audio[i], work) for i, scene in enumerate(SCENES)]
        with ProcessPoolExecutor(args.workers, mp_context=multiprocessing.get_context('spawn')) as pool:
            for i, title in enumerate(pool.map(render_clip, jobs), 1):
                print(f'{i}/{len(jobs)} · {title}', flush=True)
        scenes, chapters, cues = [], [], ['WEBVTT\n\n']
        cursor = 0.
        for scene, (duration, captions) in zip(SCENES, audio, strict=True):
            scenes.append({**scene, 'start': cursor, 'duration': duration})
            if not chapters or chapters[-1]['id'] != scene['chapter']:
                chapters.append({'id': scene['chapter'], 'title': CHAPTERS[scene['chapter']], 'start': cursor})
            for start, end, caption in captions:
                cues.append(f'{timestamp(start + cursor)} --> {timestamp(end + cursor)}\n{caption}\n\n')
            cursor += duration
            chapters[-1]['end'] = cursor
        (work / 'clips.txt').write_text(''.join(f"file 'scene-{i}.mp4'\n" for i in range(len(scenes))))
        metadata = f';FFMETADATA1\ntitle={TITLE}\n'
        for ch in chapters:
            metadata += (f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(ch["start"] * 1000)}\n'
                         f'END={round(ch["end"] * 1000)}\ntitle={ch["title"]}\n')
        (work / 'chapters.txt').write_text(metadata, encoding='utf-8')
        movie = work / 'reducer-guide.mp4'
        subprocess.run(FFMPEG + ['-f', 'concat', '-i', 'clips.txt', '-i', 'lesson.wav', '-i', 'chapters.txt',
                                 '-map', '0:v', '-map', '1:a', '-map_metadata', '2', '-map_chapters', '2',
                                 '-c:v', 'copy', '-c:a', 'aac', '-b:a', '64k', '-metadata:s:a:0', 'language=hye',
                                 '-movie_timescale', '1000', '-video_track_timescale', '12000',
                                 '-movflags', '+faststart', movie.name], cwd=work, check=True)
        probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_chapters',
                                                    '-show_streams', '-of', 'json', str(movie)]))
        av = [s for s in probe['streams'] if s['codec_type'] in ('video', 'audio')]
        if ([s['codec_name'] for s in av] != ['h264', 'aac'] or len(probe['chapters']) != len(chapters)
                or any(abs(float(s['duration']) - cursor) > .12 for s in av)
                or movie.stat().st_size > 99_000_000):
            raise ValueError('Տեսանյութի տևողությունը, բաժինները, ձևաչափը կամ չափը չեն համապատասխանում։')
        revision = sha256(movie.read_bytes()).hexdigest()[:12]
        manifest = {'title': TITLE, 'duration': cursor, 'width': W, 'height': H, 'media_revision': revision, 'chapters': chapters,
                    'scenes': scenes, 'voice': {'type': 'Հայերեն սինթեզված ձայն', 'model': 'hy_AM-gor-medium',
                                                'source': 'https://huggingface.co/davit312/piper-TTS-Armenian'}}
        (work / 'lesson.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        (work / 'reducer-guide.hy.vtt').write_text(''.join(cues).rstrip('\n') + '\n', encoding='utf-8')
        frame(SCENES[0], 1, 0).save(work / 'poster.jpg', quality=92)
        # Finish the player and stage the complete set on the destination filesystem before replacing files.
        with tempfile.TemporaryDirectory(dir=output) as staging:
            stage = Path(staging)
            assets = ('reducer-guide.mp4', 'reducer-guide.hy.vtt', 'lesson.json', 'poster.jpg')
            for name in assets:
                shutil.copyfile(work / name, stage / name)
            page = 'reduktor_video.html'
            subprocess.run([sys.executable, str(ROOT / 'source/video_page.py'), '--lesson', str(stage / 'lesson.json'),
                            '--output', str(stage / page)], check=True)
            for name in assets:
                (stage / name).replace(output / name)
            (stage / page).replace(ROOT / page)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice-model', type=Path, required=True)
    parser.add_argument('--cache', type=Path, default=Path(tempfile.gettempdir()) / 'gago-reducer-video')
    parser.add_argument('--workers', type=int, default=3)
    build(parser.parse_args())
