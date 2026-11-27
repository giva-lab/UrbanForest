"""Shared, deterministic input discovery for notebooks and CLI scripts."""
from pathlib import Path
import hashlib

FILES = {
    'gpkg': ('audit_cells.gpkg', 'audit_cells_BYM.gpkg', 'audit_cells*.gpkg'),
    'vehicle': ('vei_sp_2024_clean.csv', 'vei_sp_2024_clean*.csv'),
    'cellphone': ('cel_sp_2024_clean.csv', 'cel_sp_2024_clean*.csv'),
}

def locate(project, input_dir=None, required=('gpkg','vehicle','cellphone')):
    project = Path(project).resolve()
    if input_dir is not None:
        specified = Path(input_dir)
        if not specified.is_absolute():
            specified = (project / specified).resolve()
        dirs = [specified]
    else:
        dirs = [project/'input', project, project.parent/'input', project.parent]
    found = {}
    for kind in required:
        for folder in dirs:
            if not folder.is_dir():
                continue
            matches = sorted({p.resolve() for pattern in FILES[kind]
                              for p in folder.glob(pattern) if p.is_file() and p.stat().st_size})
            if len(matches) > 1:
                def digest(path):
                    h = hashlib.sha256()
                    with path.open('rb') as stream:
                        for chunk in iter(lambda: stream.read(1024*1024), b''):
                            h.update(chunk)
                    return h.digest()
                if len({digest(p) for p in matches}) != 1:
                    raise FileNotFoundError(
                        f'Ambiguous {kind} in {folder}: different files match: {matches}. '
                        'Keep only the intended file in input/.')
                print(f'INFO: {len(matches)} identical copies of {kind}; using {matches[0].name}')
            if matches:
                found[kind] = matches[0]
            if kind in found:
                break
        if kind not in found:
            raise FileNotFoundError(f'Missing {kind}; searched: {[str(x) for x in dirs]}; patterns: {FILES[kind]}')
    return found
