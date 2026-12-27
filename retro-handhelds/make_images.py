import concurrent.futures as cf, json, pathlib, subprocess, tempfile
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent / 'RetroHandhelds'
ASSETS = ROOT / 'src/main/resources/assets/retrohandhelds'
ICON = (ROOT / 'docs/icon-400.png').as_uri()  # its handheld screen holds the game picture
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

SIGNATURE = 'Made by An0mz'
TAGLINE = 'Slot in a cartridge and play.'
HEADERS = [
    ('play', 'Ways to play', 'item/handheld.png'),
    ('games', 'What it plays', 'item/cartridge.png'),
    ('start', 'Get started', 'item/remote.png'),
    ('help', 'Good to know', 'block/console_front.png'),
]

# Colours come from the console, cartridge and handheld textures.
CSS = '''
@import url('https://fonts.googleapis.com/css2?family=Jersey+10&display=block');
*{box-sizing:border-box;margin:0} html,body{overflow:hidden;background:transparent}
body{font-family:'Jersey 10';color:#e8e0cc;-webkit-font-smoothing:none}
img,.px{image-rendering:pixelated}
.abs,.shell,.screen,.label{position:absolute}
.shell{inset:0;background:#a6aab2;border:4px solid #2c2d32;box-shadow:inset 4px 4px 0 #c8cbd0,inset -4px -4px 0 #7a7f85}
.screen{background:#0a100d;border:8px solid #2c2d32;box-shadow:0 0 0 4px #7a7f85;overflow:hidden}
.screen:before{content:'';position:absolute;inset:0;background:repeating-linear-gradient(#ffffff09 0 2px,transparent 2px 4px)}
.label{background:#e8e0cc;border:4px solid #55595f;color:#2c2d32}
.label:before{content:'';position:absolute;left:0;right:0;top:0;height:8px;background:#c0392b}
'''

def tex(p):
    f = ASSETS / 'textures' / p
    assert f.exists(), f
    return f.as_uri()

def scene(w, style=''):
    """The 60x40 game picture, w px wide."""
    s = w / 180
    return f'<div class="abs px" style="width:{w}px;height:{w*2/3}px;background:url({ICON}) {-110*s}px {-116*s}px/{400*s}px;{style}"></div>'

def handheld(k, style):
    return f'''<div class=abs style="width:{128*k}px;height:{80*k}px;{style}">
<img class=abs src="{tex('gui/handheld_face.png')}" style="width:{128*k}px;left:0;top:0">
{scene(60*k, f'left:{34*k}px;top:{12*k}px')}</div>'''

def model(name):
    """A block model's boxes, with texture names resolved to files."""
    m = json.loads((ASSETS / f'models/block/{name}.json').read_text())
    t = {k: tex(v.split(':')[1] + '.png') for k, v in m['textures'].items() if v.startswith('retrohandhelds:')}
    if 'elements' not in m:  # minecraft:block/orientable
        side = dict(uv=[0, 0, 16, 16], texture='#side')
        m['elements'] = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': dict(
            north=dict(side, texture='#front'), west=side, up=dict(side, texture='#top'))}]
    return [dict(a=e['from'], b=e['to'], f={d: [t[f['texture'][1:]], f['uv']] for d, f in e['faces'].items()
            if d in ('north', 'west', 'up')}) for e in m['elements']]

def blocks(parts, k, left, top, extra=''):
    """Draws (model, x, y) blocks in 3D from the front. x counts to the viewer's right, k is px per texel."""
    data = [dict(e, x=x, y=y) for name, x, y in parts for e in model(name)]
    return f'''<div class="abs scene3d" data-k="{k}" data-e='{json.dumps(data)}'
style="left:{left}px;top:{top}px;transform-style:preserve-3d;transform:rotateX(-24deg) rotateY(-32deg)">{extra}</div>'''

SCRIPT = '''<script>
for(const s of document.querySelectorAll('.scene3d')){const k=+s.dataset.k;
 for(const e of JSON.parse(s.dataset.e)){const [x0,y0,z0]=e.a,[x1,y1,z1]=e.b,X=e.x*16,Y=e.y*16;
  const cx=X+8-(x0+x1)/2,cy=8-(y0+y1)/2-Y,cz=8-(z0+z1)/2,dx=x1-x0,dy=y1-y0,dz=z1-z0;
  const side={north:[dx,dy,cx,cy,8-z0,'',1],west:[dz,dy,X+8-x0,cy,cz,'rotateY(90deg)',.68],up:[dx,dz,cx,8-y1-Y,cz,'rotateX(90deg) rotate(180deg)',1.12]};
  for(const [d,[img,uv]] of Object.entries(e.f)){const [w,h,x,y,z,r,l]=side[d];if(!w||!h)continue;
   const f=document.createElement('div'),W=w*k,H=h*k,sx=W/(uv[2]-uv[0]),sy=H/(uv[3]-uv[1]);f.className='abs px';
   f.style.cssText=`width:${W}px;height:${H}px;left:${-W/2}px;top:${-H/2}px;background:url(${img}) ${-uv[0]*sx}px ${-uv[1]*sy}px/${16*sx}px ${16*sy}px;filter:brightness(${l});transform:translate3d(${x*k}px,${y*k}px,${z*k}px) ${r}`;
   s.appendChild(f);}}}
</script>'''

def title(text, color, dark, top):
    sh = ','.join(f'0 {i}px 0 {dark}' for i in range(2, 9, 2))
    return f'<div class=abs style="left:52px;top:{top}px;font-size:112px;line-height:1;color:{color};text-shadow:{sh}">{text}</div>'

def banner():
    return f'''<div class=shell></div><div class=screen style="left:20px;top:20px;right:20px;bottom:48px"></div>
{title('RETRO', '#e8e0cc', '#8f8872', 34)}{title('HANDHELDS', '#e0483b', '#7d211a', 122)}
<div class=abs style="left:56px;top:228px;font-size:30px;line-height:1;color:#a6aab2">{TAGLINE}</div>
<div class=abs style="left:28px;bottom:18px;width:12px;height:12px;background:#ff5a48;box-shadow:0 0 0 4px #7d211a"></div>
{handheld(3, 'left:490px;top:38px;filter:drop-shadow(0 8px 0 #0008)')}'''

def ways():
    names = ['On a console', 'On a wall of TVs', 'In your hands', 'With a remote']
    labels = ''.join(f'<div class=abs style="left:{32+i*209}px;top:216px;width:209px;text-align:center;font-size:27px;line-height:1">{n}</div>' for i, n in enumerate(names))
    # TVs: 3x2 joined into one screen, with the bezel only on the outside edges
    tvs = [('tv_base', x, y) for x in range(3) for y in range(2)]
    tvs += [('tv_edge_up', x, 1) for x in range(3)] + [('tv_edge_down', x, 0) for x in range(3)]
    tvs += [('tv_edge_left', 0, y) for y in range(2)] + [('tv_edge_right', 2, y) for y in range(2)]
    k = 3
    pic = scene(46*k, f'left:{-7*k}px;top:{-23*k}px;height:{30*k}px;transform:translateZ({8.1*k}px)')
    return f'''<div class=shell></div><div class=screen style="left:20px;top:20px;right:20px;bottom:20px"></div>
{blocks([('console', 0, 0), ('console_cartridge', 0, 0)], 6, 138, 136, scene(72, 'left:-36px;top:-30px;transform:translateZ(48.6px)'))}
{blocks(tvs, k, 296, 146, pic)}
{handheld(1.5, 'left:458px;top:66px')}
<img class=abs src="{tex('item/remote.png')}" style="left:690px;top:52px;width:144px;filter:drop-shadow(3px 0 #a6aab2) drop-shadow(-3px 0 #a6aab2) drop-shadow(0 3px #a6aab2) drop-shadow(0 -3px #a6aab2)">{labels}'''

def strip(text, icon, size):
    pins = ''.join(f'<div class=abs style="right:{24+i*20}px;top:20px;width:12px;height:32px;background:#d9a93a;border-bottom:8px solid #a67f28"></div>' for i in range(4))
    return f'''<div class=shell></div><div class=label style="left:12px;top:10px;width:740px;height:52px"></div>
<img class=abs src="{tex(icon)}" style="left:32px;top:24px;width:32px">
<div class=abs style="left:84px;top:22px;font-size:{size}px;line-height:36px;color:#2c2d32">{text}</div>{pins}'''

JOBS = {'banner': (900, 320, banner()), 'ways-to-play': (900, 280, ways()), 'signature': (900, 72, strip(SIGNATURE, 'item/handheld.png', 34))}
for k, t, i in HEADERS:
    JOBS['header-' + k] = (900, 72, strip(t, i, 42))

def render(name):
    w, h, body = JOBS[name]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d) / 'p.html'
        page.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}body{{width:{w}px;height:{h}px;position:relative}}</style><body>{body}{SCRIPT}', encoding='utf-8')
        out = HERE / f'{name}.png'
        subprocess.run([CHROME, '--headless=new', f'--user-data-dir={d}/prof', '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2', f'--window-size={w},{h}', '--virtual-time-budget=5000', f'--screenshot={out}', page.as_uri()], check=True, capture_output=True, timeout=60)
    return name, out.stat().st_size

with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(render, JOBS):
        print(*r)
