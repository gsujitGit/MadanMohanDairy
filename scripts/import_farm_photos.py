"""Install exact owner-provided photographs. No image generation or retouching.
Run after downloading the attached originals:
    python scripts/import_farm_photos.py "C:\\Users\\Admin\\Downloads"
Uses only filenames listed in the manifest. Never copies personal unrelated files.
"""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def install(source):
    manifest=json.loads((ROOT/'farm_assets_manifest.json').read_text(encoding='utf-8'))
    destination=ROOT/'public'/'assets'/'farm'
    destination.mkdir(parents=True,exist_ok=True)
    report=[]
    missing=[]
    for item in manifest:
        original=source/item['file']
        target=destination/item['target']
        if not original.is_file():
            missing.append(item['file'])
            continue
        expected_suffix=original.suffix.lower()
        header=original.read_bytes()[:12]
        if not ((expected_suffix=='.webp' and header[:4]==b'RIFF' and header[8:12]==b'WEBP') or (expected_suffix=='.png' and header[:8]==b'\x89PNG\r\n\x1a\n')):
            raise ValueError('Unexpected image signature: '+item['file'])
        digest=hashlib.sha256(original.read_bytes()).hexdigest()
        if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Different existing asset; review before replacing: '+str(target))
        shutil.copyfile(original,target)
        if hashlib.sha256(target.read_bytes()).hexdigest()!=digest:
            raise RuntimeError('Copy verification failed: '+str(target))
        report.append({'file':item['file'],'asset':str(target.relative_to(ROOT)),'sha256':digest})
    report_path=ROOT/'work-assets'/'import-report.json'
    report_path.parent.mkdir(exist_ok=True)
    report_path.write_text(json.dumps({'copied':report,'missing':missing},indent=2),encoding='utf-8')
    print('Imported',len(report),'of',len(manifest),'original images.')
    if missing:
        print('Missing supplied files:\n'+'\n'.join(missing))
        raise SystemExit(1)
    print('All source image copies verified without modification.')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    install(parser.parse_args().source.resolve())
