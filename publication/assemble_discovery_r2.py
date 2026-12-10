"""Presentation-only overlay for the existing, exact public Forensic site.
No archive is an input to the repository. The pinned historical build is a separate workflow step.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, tempfile
from pathlib import Path, PurePosixPath

BASELINE_SHA='7196045da8775406b1be224fbb4be03baf643bbe'
BASELINE_TREE='3d21941b48a70a708c09ebedbef368468bde1109'
BASELINE_MANIFEST_SHA='216afcfe84def08afb1098e577fabf9e1cfec756bc9d40fce5d1cec70a701673'
CHANGED={'index.html','presentation-r1.js',*('collection/'+s+'/evidence.html' for s in ('baseball','cds','flights','football','metro2','mortgage','msbf'))}
ADDED={'discovery-r1.css','evidence/CDS_Executive_Scorecard_Preview.png'}
DOWNLOADS={'downloads/Forensic_Scorecard_Kit.zip','downloads/Forensic_Scorecard_Teaching_Kit.zip','downloads/Forensic_Teaching_Kit_SHA256.txt','downloads/SHA256SUMS.txt'}
KIT_SHA='d8ea95d3d9412b4731fc3dafe9a2e142f4d9d0d367218ab02e58a92800ee5394'

def digest(b): return hashlib.sha256(b).hexdigest()
def safe_name(s):
    if not isinstance(s,str) or not s or any(x in s for x in ('\\','\0','\r','\n',':')): raise ValueError('Invalid path')
    p=PurePosixPath(s)
    if p.is_absolute() or any(x in ('','.','..') for x in p.parts) or p.as_posix()!=s: raise ValueError('Unsafe path '+repr(s))
    return s

def rows(data):
    out={}
    for r in data:
        n=safe_name(r['path']); b=r['bytes']; h=r['sha256']
        if n in out or type(b) is not int or b<0 or not re.fullmatch('[0-9a-f]{64}',h) or r.get('mode','100644')!='100644': raise ValueError('Invalid or duplicate manifest row '+n)
        out[n]={'bytes':b,'sha256':h}
    if len({x.casefold() for x in out})!=len(out): raise ValueError('Case-ambiguous paths')
    return out

def inventory(root):
    if root.is_symlink() or not root.is_dir(): raise ValueError('Missing real directory '+str(root))
    out={}
    for p in root.rglob('*'):
        if p.is_symlink(): raise ValueError('Symlink not permitted '+str(p))
        if p.is_dir():continue
        if not p.is_file(): raise ValueError('Nonregular file')
        b=p.read_bytes(); out[safe_name(p.relative_to(root).as_posix())]={'bytes':len(b),'sha256':digest(b)}
    if len({x.casefold() for x in out})!=len(out): raise ValueError('Case-ambiguous input')
    return out

def exact(actual,expected,label):
    if actual!=expected: raise ValueError(label+' differs: '+json.dumps({'missing':sorted(expected.keys()-actual.keys()),'extra':sorted(actual.keys()-expected.keys()),'changed':sorted(k for k in actual.keys()&expected.keys() if actual[k]!=expected[k])}))

def run(baseline,overlay,manifest,expected_manifest_sha,baseline_manifest,output,receipt,expected_commit=None,repo_root=None):
    for p in (baseline,overlay,manifest,baseline_manifest):
        if p.is_symlink():raise ValueError('Symlink input forbidden')
    baseline=baseline.resolve();overlay=overlay.resolve();output=output.resolve();receipt=receipt.resolve()
    raw=manifest.read_bytes()
    if digest(raw)!=expected_manifest_sha:raise ValueError('Manifest identity differs')
    m=json.loads(raw)
    if m['schema']!='forensic-discovery-presentation-r2-source-only' or m['baseline_commit']!=BASELINE_SHA or m['baseline_tree']!=BASELINE_TREE or m['baseline_manifest_sha256']!=BASELINE_MANIFEST_SHA:raise ValueError('Unexpected baseline or manifest schema')
    if expected_commit is not None:
        if not re.fullmatch('[0-9a-f]{40}',expected_commit) or os.getenv('GITHUB_SHA')!=expected_commit or os.getenv('GITHUB_REF')!='refs/heads/main' or repo_root is None:raise ValueError('Wrong dispatch ref/commit')
        if subprocess.check_output(['git','-C',str(repo_root),'rev-parse','HEAD'],text=True).strip()!=expected_commit:raise ValueError('Checkout differs from dispatch')
    baseline_raw=baseline_manifest.read_bytes()
    if digest(baseline_raw)!=BASELINE_MANIFEST_SHA:raise ValueError('Accepted baseline manifest changed')
    before=rows(m['baseline_files']);after=rows(m['files']);exact(before,rows(json.loads(baseline_raw)['after_files']),'Original accepted manifest')
    if len(before)!=57 or len(after)!=59 or set(before)-set(after) or set(after)-set(before)!=ADDED or {k for k in before if before[k]!=after[k]}!=CHANGED:raise ValueError('Unexpected presentation delta')
    if {k for k in before if k.startswith('downloads/')}!=DOWNLOADS or {k for k in after if k.startswith('downloads/')}!=DOWNLOADS:raise ValueError('Unexpected download inventory')
    exact({k:before[k] for k in DOWNLOADS},{k:after[k] for k in DOWNLOADS},'All four download identities')
    for n in ('Forensic_Scorecard_Kit.zip','Forensic_Scorecard_Teaching_Kit.zip'):
        if before['downloads/'+n]!={'bytes':586247,'sha256':KIT_SHA}:raise ValueError('Teaching ZIP identity differs')
    exact(inventory(baseline),before,'Exact historical generated site (57)')
    exact(inventory(overlay),{k:after[k] for k in CHANGED|ADDED},'Exact presentation delta (11)')
    for p in (baseline,overlay,manifest.resolve(),baseline_manifest.resolve()):
        if output==p or output.is_relative_to(p) or p.is_relative_to(output):raise ValueError('Output overlaps input')
    if output.exists():raise ValueError('Output directory must not already exist')
    if receipt==output or receipt.is_relative_to(output):raise ValueError('Private receipt inside public output')
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.forensic-discovery-',dir=output.parent) as tmp:
        stage=Path(tmp)/'pages';stage.mkdir()
        for n in after:
            src=(overlay if n in CHANGED|ADDED else baseline)/PurePosixPath(n)
            dest=stage/PurePosixPath(n);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);dest.chmod(0o644)
        exact(inventory(stage),after,'Staged full site (59)')
        if os.name!='nt' and any(p.stat().st_mode&0o777!=0o644 for p in stage.rglob('*') if p.is_file()):raise ValueError('Mode differs from 0644')
        os.replace(stage,output)
    exact(inventory(output),after,'Final site (59)')
    result={'status':'EXACT_PRESENTATION_ASSEMBLED','baseline_commit':BASELINE_SHA,'manifest_sha256':expected_manifest_sha,'expected_commit':expected_commit,'baseline_files':57,'final_files':59,'changed':sorted(CHANGED),'added':sorted(ADDED),'unchanged':48,'preserved_downloads':sorted(DOWNLOADS),'zip_source_addition':False,'analytical_execution':False,'mode_check':'0644 on Linux; Windows mode not certified' if os.name=='nt' else '0644 verified'}
    receipt.parent.mkdir(parents=True,exist_ok=True);receipt.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result));return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('baseline','overlay','manifest','baseline-manifest','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True);p.add_argument('--expected-commit');p.add_argument('--repo-root',type=Path)
    a=p.parse_args()
    try:run(a.baseline,a.overlay,a.manifest,a.manifest_sha256,a.baseline_manifest,a.output,a.receipt,a.expected_commit,a.repo_root)
    except (OSError,ValueError,KeyError,TypeError,subprocess.CalledProcessError) as exc:p.exit(2,'Publication refused: '+str(exc)+'\n')
