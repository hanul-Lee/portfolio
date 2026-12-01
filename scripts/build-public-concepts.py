"""Regenerate public concept illustrations with .venv-fonts/bin/python."""
from pathlib import Path
from runpy import run_path
for name in ['kanban']:
    run_path(str(Path(__file__).with_name('build-'+name+'-concepts.py')))
run_path(str(Path(__file__).with_name('build-data-samples.py')))
