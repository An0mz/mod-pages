import os, subprocess, concurrent.futures as cf, pathlib, tempfile
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent / 'MasterfulMachinery'
TEX = (ROOT / 'src/main/resources/assets/mm/textures').as_uri()
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'

ACCENT = '#7fe0a0'
SIGNATURE = 'NeoForge port by An0mz'
WORDMARK = (ROOT / '.idea/panel.png').as_uri()
TAGLINE = 'Draw the plan. Build the machine.'

HEADERS = [
    ('features', 'What you can do', 'item/wrench.png'),
    ('mods', 'Works with', 'item/network_linker.png'),
    ('start', 'Get started', 'item/blueprint.png'),
    ('credits', 'Credits', 'item/structure_builder.png'),
]
P = 'block/compat_ports/'
MODS = [
    ('Applied Energistics 2', P + 'ae2_pattern_input_cutout.png', 'both'),
    ('Botania Revived', P + 'botania_mana_input_cutout.png', 'both'),
    ('FramedBlocks', 'item/structure_builder.png', 'both'),
    ('Mystical Agriculture', 'block/base_ports/item_input_cutout.png', 'both'),
    ('Nuclear Radiation', P + 'nuclear_radiation_input_cutout.png', 'both'),
    ('Oritech', 'block/controller_cutout.png', 'both'),
    ('Replication', P + 'replication_matter_input_cutout.png', 'both'),
    ('Thaumaturge', P + 'thaumaturge_essentia_input_cutout.png', 'both'),
    ('PneumaticCraft', P + 'pncr_pressure_input_cutout.png', 'old'),
    ('Ars Nouveau', P + 'ars_source_input_cutout.png', 'old'),
    ('Astral Sorcery', P + 'astral_starlight_input_cutout.png', 'old'),
    ('Create', P + 'create_rotation_input_cutout.png', 'old'),
    ('Etheria', P + 'etheria_ether_input_cutout.png', 'old'),
    ('Mekanism', P + 'mekanism_chemical_input_cutout.png', 'old'),
    ('ProjectE', P + 'projecte_emc_input_cutout.png', 'old'),
]

CSS = f'''
@import url('https://fonts.googleapis.com/css2?family=Jersey+10&display=block');
*{{box-sizing:border-box;margin:0}} html,body{{overflow:hidden;background:transparent}}
body{{font-family:'Jersey 10';color:#eaf1ff;-webkit-font-smoothing:none}}
img,.f{{image-rendering:pixelated}}
.sheet{{position:absolute;inset:0;background-color:#1d3f9c;border:4px solid #0d2360;box-shadow:inset 0 0 0 4px #3f6fdc;
background-image:linear-gradient(#ffffff17 2px,transparent 2px),linear-gradient(90deg,#ffffff17 2px,transparent 2px),linear-gradient(#ffffff0b 1px,transparent 1px),linear-gradient(90deg,#ffffff0b 1px,transparent 1px);
background-size:80px 80px,80px 80px,16px 16px,16px 16px;background-position:8px 8px}}
.block{{position:relative;background-size:100% 100%;image-rendering:pixelated}}
.block img{{position:absolute;inset:0;width:100%;height:100%}}
'''
def tex(p):
    f = ROOT / 'src/main/resources/assets/mm/textures' / p
    assert f.exists(), f
    return f'{TEX}/{p}'
def port(icon, size):
    return f'<div class=block style="width:{size}px;height:{size}px;background-image:url({tex("block/base_block.png")})"><img src="{tex(icon)}"></div>'

def banner():
    base = tex('block/base_block.png')
    ov = {k: tex(v) for k, v in dict(I='block/base_ports/item_input_cutout.png', E='block/base_ports/energy_input_cutout.png', F='block/base_ports/fluid_input_cutout.png', G='block/gearbox_cutout.png', V='block/vent_cutout.png', X='block/circuit_cutout.png', C='block/controller_cutout.png').items()}
    return f'''<div class=sheet></div>
<img src="{WORDMARK}" style="position:absolute;left:36px;top:46px;width:500px">
<div style="position:absolute;left:52px;top:252px;font-size:34px;line-height:1">{TAGLINE}</div>
<div id=s style="position:absolute;left:706px;top:164px;transform-style:preserve-3d;transform:rotateX(-28deg) rotateY(-38deg)"></div>
<script>
const S=80,ov={ov!r},s=document.getElementById('s');
function cube(x,y,z,front,side,ghost){{
 const T=(i)=>`translate3d(${{(x-1)*S-S/2}}px,${{-y*S+S/2-S/2}}px,${{(z-.5)*S}}px) `+i;
 for(const [t,o,l] of [[`translateZ(${{S/2}}px)`,front,1],[`rotateY(90deg) translateZ(${{S/2}}px)`,side,.62],[`rotateX(90deg) translateZ(${{S/2}}px)`,'',1.25]]){{
  const d=document.createElement('div');d.className='f';
  d.style.cssText=`position:absolute;width:${{S}}px;height:${{S}}px;transform:${{T(t)}};`+(ghost?`background:#8fb4ff26;border:3px dashed #eaf1ff`:`background:${{o?`url(${{ov[o]}}) 0 0/100% 100%,`:''}}url({base}) 0 0/100% 100%;filter:brightness(${{l}})`);
  s.appendChild(d);}}}}
cube(0,0,0,'','V');cube(1,0,0,'','');cube(2,0,0,'','E');
cube(0,0,1,'I','');cube(1,0,1,'C','');cube(2,0,1,'F','G');
cube(0,1,0,'','');cube(1,1,0,'V','X');
cube(0,1,1,'V','G');
cube(2,1,0,'','',1);cube(1,1,1,'','',1);cube(2,1,1,'','',1);
</script>'''

def header(title, icon):
    return f'''<div class=sheet></div><div style="position:absolute;left:16px;top:10px">{port(icon, 52)}</div>
<div style="position:absolute;left:84px;top:14px;font-size:46px;line-height:46px">{title}</div>'''

def mods():
    def tile(m):
        return f'<div style="display:flex;align-items:center;gap:12px;width:270px;height:64px">{port(m[1],56)}<span style="font-size:28px;line-height:1">{m[0]}</span></div>'
    def group(label, k, top):
        ms = ''.join(tile(m) for m in MODS if m[2] == k)
        return f'<div style="position:absolute;left:32px;top:{top}px;font-size:32px;line-height:1;color:{ACCENT}">{label}</div><div style="position:absolute;left:32px;top:{top+42}px;width:850px;display:flex;flex-wrap:wrap;gap:8px 10px">{ms}</div>'
    return '<div class=sheet></div>' + group('1.21.1 and 26.1.2', 'both', 26) + group('1.21.1 only for now', 'old', 306)

def footer():
    return f'''<div class=sheet></div><div style="position:absolute;left:16px;top:10px">{port('item/blueprint.png', 52)}</div>
<div style="position:absolute;left:84px;top:19px;font-size:36px;line-height:36px">{SIGNATURE}</div>'''

JOBS = {'banner': (900, 320, banner()), 'works-with': (900, 572, mods()), 'signature': (900, 72, footer())}
for k, t, i in HEADERS:
    JOBS['header-' + k] = (900, 72, header(t, i))

def render(name):
    w, h, body = JOBS[name]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        page = pathlib.Path(d) / 'p.html'
        page.write_text(f'<!doctype html><meta charset=utf-8><style>{CSS}body{{width:{w}px;height:{h}px;position:relative}}</style><body>{body}', encoding='utf-8')
        out = HERE / f'{name}.png'
        subprocess.run([CHROME, '--headless=new', f'--user-data-dir={d}/prof', '--allow-file-access-from-files', '--hide-scrollbars', '--force-device-scale-factor=2', f'--window-size={w},{h}', '--virtual-time-budget=5000', f'--screenshot={out}', page.as_uri()], check=True, capture_output=True, timeout=60)
    return name, out.stat().st_size

with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(render, JOBS):
        print(*r)
