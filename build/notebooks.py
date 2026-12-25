"""Make the Colab notebooks in notebooks/ from the plain-text sources in build/nb/.

    python3 build/notebooks.py

Each source starts with a few "# key: value" lines, then cells separated by "# %%" (code), "# %% settings"
(code the reader is meant to change) or "# %% [markdown]" (text, each line starting with "# ").
  title    heading of the notebook        page     its page on the course site
  runtime  GPU or CPU                      pip      packages to install
  files    files to fetch from the repository         drive    yes: offer to save in Google Drive
The setup cells are written here, so every notebook starts the same way.
"""
import glob, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://solusegu.github.io/mlip-course'
RAW = 'https://raw.githubusercontent.com/solusegu/mlip-course/main'
COLAB = 'https://colab.research.google.com/github/solusegu/mlip-course/blob/main/notebooks'
PIN = '"torch<2.16"'        # mace-torch 0.3.17 does not import with torch 2.16 or later
DRIVE = '''# Optional: set this to True to keep your files in Google Drive. Colab deletes its own files when you disconnect.
SAVE_TO_DRIVE = False

if SAVE_TO_DRIVE:
    from google.colab import drive
    drive.mount("/content/drive")
    %mkdir -p /content/drive/MyDrive/mlip-labs
    %cd /content/drive/MyDrive/mlip-labs'''


def colab_url(name): return f'{COLAB}/{name}.ipynb'


def parse(path):
    head, *cells = re.split(r'(?m)^# %%', open(path, encoding='utf-8').read())
    meta = dict(re.findall(r'(?m)^# (\w+): (.*)$', head)); out = []
    for c in cells:
        kind, _, body = c.partition('\n'); kind = kind.strip(); body = body.strip('\n')
        if kind == '[markdown]': out.append(('markdown', re.sub(r'(?m)^# ?', '', body), []))
        else: out.append(('code', body, ['settings'] if kind == 'settings' else []))
    return meta, out


def build(path):
    name = os.path.basename(path)[:-3]; meta, cells = parse(path)
    gpu = meta['runtime'] == 'GPU'
    intro = (f'# {meta["title"]}\n\nThis notebook goes with [{meta["where"]}]({SITE}/{meta["page"]}#lab) of the course. Read that page first.\n\n'
             + ('**Turn on the GPU:** Runtime → Change runtime type → T4 GPU → Save.\n\n' if gpu else '**No GPU needed.** Leave the runtime on CPU to save your free allowance.\n\n')
             + 'Then run the cells from top to bottom with Shift+Enter. Start with small settings, check that everything works, and raise them afterwards.')
    setup = ['# Install the packages and fetch the course files. If Colab asks you to restart, restart and carry on from the next cell.']
    if meta.get('pip'): setup.append('%pip install -q ' + (PIN + ' ' if 'mace-torch' in meta['pip'] else '') + meta['pip'])
    for f in meta.get('files', '').split(): setup.append(f'!wget -q -O {os.path.basename(f)} {RAW}/{f}')
    setup.append('import warnings; warnings.filterwarnings("ignore")')
    full = [('markdown', intro, [])] + ([('code', DRIVE, ['drive'])] if meta.get('drive') == 'yes' else []) + [('code', '\n'.join(setup), ['setup'])] + cells
    nb = {'nbformat': 4, 'nbformat_minor': 5, 'metadata': {
              'colab': {'name': f'{name}.ipynb', 'provenance': []}, **({'accelerator': 'GPU'} if gpu else {}),
              'kernelspec': {'name': 'python3', 'display_name': 'Python 3'}, 'language_info': {'name': 'python'}}, 'cells': []}
    for i, (t, src, tags) in enumerate(full):
        c = {'cell_type': t, 'id': f'{name}-{i:02d}', 'metadata': {'tags': tags} if tags else {}, 'source': src.splitlines(keepends=True)}
        if t == 'code': c.update(execution_count=None, outputs=[])
        nb['cells'].append(c)
    json.dump(nb, open(f'{ROOT}/notebooks/{name}.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return name, meta


if __name__ == '__main__':
    made = [build(p) for p in sorted(glob.glob(f'{ROOT}/build/nb/*.py'))]
    print(f'wrote {len(made)} notebooks:', ', '.join(n for n, _ in made))
