"""Export independent draft volumes and one collected edition from saved sources."""
import argparse, json, subprocess, sys
from pathlib import Path
from build import run, VOLUMES

def export(state, out, render=True):
    state=state.resolve(); out=out.resolve()
    if not (state/'sources').is_dir():
        raise ValueError('Saved sources directory required; no network import')
    if out.exists() and any(out.iterdir()):
        raise ValueError('Output directory must be new or empty; preserve previous artifacts')
    if out==state or state in out.parents or out in state.parents:
        raise ValueError('Source and output directories must be separate')
    out.mkdir(parents=True,exist_ok=True)
    manifest={}
    for name in ('inner','outer','misc','all'):
        dest=out/name
        report=run(state,dest,offline=True,volume=name)
        if render:
            subprocess.run([sys.executable,str(Path(__file__).with_name('render.py')),str(dest)],check=True,timeout=900)
        manifest[name]=dict(report,html=f'{name}/draft.html',pdf=f'{name}/draft.pdf' if render else None)
    (out/'volumes.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return manifest

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--state',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--html-only',action='store_true')
    a=p.parse_args()
    export(a.state,a.out,render=not a.html_only)
