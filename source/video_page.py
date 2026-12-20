"""Տեսադասի ժամանակացույցից պատրաստում է հայերեն նվագարկչի էջը։"""
import argparse
from html import escape
import json
from pathlib import Path
from string import Template
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
MOVIE = "video/reducer-guide.mp4"


def timestamp(seconds):
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes:02}:{seconds:02}"


def seek_link(start, title, movie, chapter=False):
    seconds = f"{start:.3f}".rstrip("0").rstrip(".")
    kind = "chapter" if chapter else "scene"
    return (f'<a class="seek {kind}-link" href="{movie}#t={seconds}" data-start="{seconds}">'
            f'<time datetime="PT{seconds}S">{timestamp(start)}</time> {escape(title)}</a>')


def render_scene(scene, movie):
    extra = "".join(f'<p class="{key}">{escape(scene[key])}</p>'
                    for key in ("note", "formula") if scene.get(key))
    return (f'<article class="scene"><h3>{seek_link(scene["start"], scene["title"], movie)}</h3>'
            f'<p>{escape(scene["speech"])}</p>{extra}</article>')


def render_page(lesson):
    # Keep returning viewers' media and captions in step with this page's timestamps.
    revision = lesson.get('media_revision')
    suffix = '?v=' + quote(revision, safe='') if revision else ''
    movie = MOVIE + suffix
    chapters = []
    transcript = []
    for chapter in lesson["chapters"]:
        chapters.append(f'<li>{seek_link(chapter["start"], chapter["title"], movie, chapter=True)}</li>')
        scenes = [render_scene(scene, movie) for scene in lesson["scenes"] if scene["chapter"] == chapter["id"]]
        transcript.append(f'<details><summary>{escape(chapter["title"])}</summary>{"".join(scenes)}</details>')
    return PAGE.substitute(
        title=escape(lesson["title"]), duration=timestamp(lesson["duration"]),
        count=len(chapters), first_scene=escape(lesson["scenes"][0]["title"]),
        chapters="\n".join(chapters), transcript="\n".join(transcript), movie=movie, suffix=suffix,
    )


PAGE = Template(r"""<!doctype html>
<html lang="hy">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6f5ee">
  <meta name="description" content="Տարբերակ 4-ի շարժաբերի աշխատանքը՝ շարժիչից մինչև թիակ։ Հայերեն տեսադաս՝ լիսեռների պտույտի, ատամնազույգերի, փոխանցման հաշվարկի և A3 գծագրի մասին։">
  <title>$title · Մեքենամասերի տեսություն</title>
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <style>
    :root{color-scheme:light;font:16px/1.65 "Noto Sans Armenian",system-ui,sans-serif;color:#243f35;background:#f6f5ee;--ink:#243f35;--muted:#52665a;--line:#cfd8cc;--paper:#fffef8;--green:#286149}
    *{box-sizing:border-box}body{margin:0}a{color:var(--green);text-underline-offset:.2em}button,input,select{font:inherit}
    :focus-visible{outline:3px solid #ae7018;outline-offset:3px}[hidden]{display:none!important}
    .skip{position:absolute;left:12px;top:-8em;background:white;padding:9px}.skip:focus{top:8px}
    main,nav.crumbs{width:min(1280px,calc(100% - 64px));margin-inline:auto}
    nav.crumbs{display:flex;align-items:center;flex-wrap:wrap;gap:.45rem;padding:24px 0;font-size:.85rem;border-bottom:1px solid var(--line)}
    nav a{text-decoration:none}nav a:hover,.seek:hover{text-decoration:underline}
    header{padding:30px 0 22px}header p{margin:0;color:var(--muted);font-size:.92rem}
    h1,h2,h3{line-height:1.35}h1{font-size:clamp(1.6rem,3vw,2.7rem);margin:.25em 0 .4em;letter-spacing:-.03em}
    h2{font-size:1.2rem;margin:0 0 14px}h3{font-size:1rem;margin:0}
    .columns{display:grid;grid-template-columns:minmax(0,2.35fr) minmax(230px,1fr);gap:24px;align-items:start}
    .player,.panel{border-radius:14px;overflow:hidden}.player{color:#fff;background:#1f3930}
    video{display:block;width:100%;aspect-ratio:16/9;background:#11231d}.toolbar{padding:15px 18px}
    .toolbar p{margin:0 0 .5em}.toolbar p:empty{display:none}.now{font-size:.95rem;font-weight:650}.controls{display:flex;align-items:center;flex-wrap:wrap;gap:.65rem 1.25rem;font-size:.86rem}
    .controls a{color:#e4ecb9}.controls select{background:#fff;color:var(--ink);margin-inline-start:.35em;border-radius:5px}
    .panel{border:1px solid var(--line);padding:19px;background:var(--paper)}
    .chapters{list-style:none;padding:0;margin:0}.chapters li+li{border-top:1px solid var(--line)}
    .seek{display:flex;gap:14px;align-items:baseline;text-decoration:none;line-height:1.5;color:var(--ink)}
    .chapter-link{padding:10px 8px;font-size:.92rem;border-radius:5px}.chapter-link[aria-current]{color:#144e35;background:#e5f0df}
    time{color:var(--green);font-size:.82rem;font-weight:650;font-variant-numeric:tabular-nums;flex-shrink:0}
    .below{margin:36px 0 64px}.resources ul{margin:0;padding-inline-start:20px}.resources li{margin:9px 0}
    .search{display:block;margin:12px 0 .5em;font-size:.9rem}.search input{display:block;width:100%;margin-top:.4em;padding:9px 12px;border:1px solid #93a695;border-radius:7px;background:var(--paper);color:var(--ink)}
    .result{color:var(--muted);font-size:.86rem}.result:empty{display:none}
    details{background:var(--paper);border:1px solid var(--line);border-radius:9px;margin:10px 0}
    summary{padding:13px 15px;cursor:pointer;font-weight:650}.scene{padding:16px;border-top:1px solid var(--line);overflow-wrap:anywhere}
    .scene p{margin:.65em 0 0}.scene .note{color:var(--muted);font-size:.91rem}.scene .formula{background:#edf1e5;border-radius:5px;padding:.4em .7em;font-variant-numeric:tabular-nums}
    .scene:has([aria-current]){box-shadow:inset 3px 0 var(--green)}
    @media(max-width:800px){.columns{grid-template-columns:1fr;gap:15px}main,nav.crumbs{width:calc(100% - 30px)}nav.crumbs{padding:14px 0}header{padding:19px 0 15px}.below{margin-top:25px}.resources{margin-top:9px}}
  </style>
</head>
<body>
<a class="skip" href="#lesson-video">Անցնել տեսանյութին</a>
<nav class="crumbs" aria-label="Էջի դիրքը"><a href="index.html">Մեքենամասերի տեսություն</a> / <span aria-current="page">Տեսադաս</span></nav>
<main>
  <header><h1>$title</h1><p>Տարբերակ 4 · $duration · $count գլուխ · Հայերեն ձայն և ենթագրեր</p></header>
  <div class="columns">
    <section class="player" aria-label="Տեսանյութ">
      <video id="lesson-video" controls playsinline preload="metadata" poster="video/poster.jpg$suffix" aria-label="$title">
        <source src="$movie" type="video/mp4">
        <track kind="captions" src="video/reducer-guide.hy.vtt$suffix" srclang="hy" label="Հայերեն">
        <a href="$movie">Բացել տեսանյութը</a>
      </video>
      <div class="toolbar"><p class="now" id="now" hidden aria-live="polite">$first_scene</p>
        <div class="controls">
          <label id="rate-control" hidden>Արագություն <select id="rate"><option value="0.75">0,75×</option><option selected value="1">1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option><option value="2">2×</option></select></label>
          <a href="$movie" download>Ներբեռնել տեսանյութը (MP4)</a><a href="video/reducer-guide.hy.vtt$suffix" download>Ներբեռնել ենթագրերը (VTT)</a>
        </div><p id="message" role="status"></p>
      </div>
    </section>
    <nav class="panel" aria-labelledby="chapters-title"><h2 id="chapters-title">Տեսադասի գլուխները</h2><ol class="chapters">$chapters</ol></nav>
  </div>
  <div class="columns below">
    <section aria-labelledby="transcript-title"><h2 id="transcript-title">Տեսադասի սղագրությունը</h2>
      <label id="search-control" class="search" hidden>Որոնել սղագրության մեջ<input type="search" id="query" autocomplete="off" placeholder="Օրինակ՝ կցորդիչ" aria-controls="transcript"></label>
      <p class="result" id="result" role="status"></p>
      <div id="transcript">$transcript</div>
    </section>
    <aside class="panel resources"><h2>Սխեման, հաշվարկն ու գծագիրը</h2><ul>
      <li><a href="bacatrutyun.html#scheme">Շարժաբերի սխեման՝ մասերի անուններով</a></li>
      <li><a href="kinematik_hashvark.html">Ռեդուկտորի ամբողջ հաշվարկը</a></li>
      <li><a href="bacatrutyun.html">Քայլ առ քայլ բացատրություն</a></li>
      <li><a href="harmanadasum_A3.html">Ռեդուկտորի հարմարադասումը</a></li>
      <li><a href="harmanadasum_A3.pdf">Տպել A3 գծագիրը (PDF)</a></li>
    </ul></aside>
  </div>
</main>
<script>
(() => {
  const byId = id => document.getElementById(id);
  const video = byId('lesson-video'), rate = byId('rate'), query = byId('query');
  const chapters = [...document.querySelectorAll('.chapter-link')];
  const scenes = [...document.querySelectorAll('.scene-link')];
  for (const id of ['now', 'rate-control', 'search-control']) byId(id).hidden = false;

  function markCurrent(links) {
    const current = links.findLast(link => Number(link.dataset.start) <= video.currentTime);
    for (const link of links) {
      if (link === current) link.setAttribute('aria-current', 'time');
      else link.removeAttribute('aria-current');
    }
    return current;
  }
  function update() {
    markCurrent(chapters);
    const current = markCurrent(scenes);
    if (current) {
      const title = current.lastChild.textContent.trim();
      if (byId('now').textContent !== title) byId('now').textContent = title;
    }
  }
  video.addEventListener('timeupdate', update);
  video.addEventListener('loadedmetadata', update);
  video.addEventListener('error', () => { byId('message').textContent = 'Տեսանյութը չբեռնվեց։ Փորձիր ներբեռնել MP4 ֆայլը։'; });
  rate.addEventListener('change', () => { video.playbackRate = Number(rate.value); });
  video.addEventListener('ratechange', () => { rate.value = String(video.playbackRate); });

  let pendingSeek = null;
  function seek(start, play) {
    const apply = () => {
      pendingSeek = null;
      video.currentTime = Math.min(start, video.duration);
      if (play) video.play().catch(() => { byId('message').textContent = 'Շարունակելու համար սեղմիր նվագարկման կոճակը։'; });
      update();
    };
    if (pendingSeek) video.removeEventListener('loadedmetadata', pendingSeek);
    if (video.readyState >= 1) apply();
    else {
      pendingSeek = apply;
      video.addEventListener('loadedmetadata', apply, {once:true});
      if (video.networkState === video.NETWORK_EMPTY) video.load();
    }
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('.seek');
    if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    history.replaceState(null, '', '#t=' + link.dataset.start);
    seek(Number(link.dataset.start), true);
    video.scrollIntoView({block:'center'});
    video.focus({preventScroll:true});
  });
  const initial = location.hash.match(/^#t=(\d+(?:\.\d+)?)$$/);
  if (initial) seek(Number(initial[1]), false);
  update();

  const normalize = text => text.normalize('NFKC').toLocaleLowerCase('hy').replace(/և/g, 'եւ');
  const groups = [...document.querySelectorAll('#transcript details')];
  const items = [...document.querySelectorAll('.scene')].map(node => ({node, text:normalize(node.textContent + ' ' + node.closest('details').querySelector('summary').textContent)}));
  let openBeforeSearch = null;
  query.addEventListener('input', () => {
    const words = normalize(query.value.trim()).split(/\s+/).filter(Boolean);
    if (words.length && !openBeforeSearch) openBeforeSearch = groups.filter(group => group.open);
    let matches = 0;
    for (const {node, text} of items) {
      node.hidden = !words.every(word => text.includes(word));
      if (!node.hidden) matches++;
    }
    for (const group of groups) {
      group.hidden = !group.querySelector('.scene:not([hidden])');
      if (words.length) group.open = !group.hidden;
      else if (openBeforeSearch) group.open = openBeforeSearch.includes(group);
    }
    if (!words.length) openBeforeSearch = null;
    byId('result').textContent = words.length ? (matches ? 'Գտնված քայլերի քանակը՝ ' + matches : 'Համընկնում չկա։ Փորձիր այլ բառ։') : '';
  });
})();
</script>
</body>
</html>
""")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson", default=ROOT / "video" / "lesson.json", type=Path)
    parser.add_argument("--output", default=ROOT / "reduktor_video.html", type=Path)
    args = parser.parse_args()
    args.output.write_text(render_page(json.loads(args.lesson.read_text(encoding="utf-8"))), encoding="utf-8")
