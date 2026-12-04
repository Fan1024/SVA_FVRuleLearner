"""Resolve an exclusive retrieval-source list independently of target selection."""

import json
from pathlib import Path

from new_agent import dataset_loader, run_io


def validate_source_dirs(value):
    """None/[] retain legacy behavior; otherwise require explicit run paths."""
    if value is None:
        return []
    if not isinstance(value, list) or any(
            not isinstance(item, (str, Path)) or not str(item).strip() for item in value):
        raise ValueError('KNOWLEDGE_SOURCE_DIRS must be None or a list of nonempty Train run paths.')
    return value


def load_knowledge_sources(value, *, runs_root, dataset_paths):
    """Validate each listed Train run against its OWN CSV, never the target CSV.

    Return only listed sources. Repeated aliases of the same directory are loaded
    once. The normal target-selection training run is never added implicitly.
    """
    sources, seen = [], set()
    root = Path(runs_root).expanduser().resolve()
    for name in validate_source_dirs(value):
        path = Path(name).expanduser()
        path = (path if path.is_absolute() else root / path).resolve()
        if path in seen:
            continue
        seen.add(path)
        metadata = json.loads((path / 'run_metadata.json').read_text(encoding='utf-8'))
        dataset = metadata.get('dataset')
        if dataset not in dataset_paths:
            raise ValueError(f'Unknown knowledge-source dataset {dataset!r}: {path}')
        dataset_path = dataset_loader.resolve_dataset_path(dataset_paths[dataset])
        directory, metadata = run_io.select_training_run(
            dataset=dataset, dataset_path=dataset_path, runs_root=root,
            training_run_dir=path)
        ids = [case['case_number'] for case in metadata['selected_cases']]
        # Explicit IDs return the source training cases while retaining the
        # loader's identity and testbench-hash verification.
        cases = dataset_loader.load_inference_cases(dataset_path, metadata, ids)
        sources.append({'directory': directory, 'metadata': metadata, 'cases': cases})
    return sources
