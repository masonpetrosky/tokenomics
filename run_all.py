"""Rebuild the public reports from a single market, staging before publication."""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from shutil import copy2, rmtree
from tempfile import mkdtemp

import pandas as pd

from tokenomics.config import ROOT
from tokenomics.dashboard import write_dashboard
from tokenomics.ranking import load_dataset, rank_settings
from tokenomics.reports import write_api, write_plans
from tokenomics.sensitivity import sensitivity
from tokenomics.snapshot import load_snapshot
from tokenomics.subscriptions import SUBSIDY_PATH, analyze_plans
from tokenomics.tables import render_reports


class RollbackError(OSError):
    """Some published paths still need manual recovery."""


@contextmanager
def staging_directory(output_root: Path) -> Iterator[Path]:
    stage = Path(mkdtemp(dir=output_root, prefix=".build-"))
    preserve = False
    try:
        yield stage
    except RollbackError:
        preserve = True
        raise
    finally:
        if not preserve:
            rmtree(stage)


def publish(stage: Path, root: Path) -> None:
    """Replace individual files atomically and restore earlier ones if a replacement fails."""
    replaced = []
    try:
        sources = [p for folder in ("outputs", "docs") for p in sorted((stage / folder).iterdir())]
        sources.extend(sorted(stage.glob("*.md")))
        for source in sources:
            relative = source.relative_to(stage)
            target = root / relative
            target.parent.mkdir(exist_ok=True)
            backup = stage / "backup" / relative
            had_original = target.exists()
            if had_original:
                backup.parent.mkdir(parents=True, exist_ok=True)
                copy2(target, backup)
            source.replace(target)
            replaced.append((target, backup if had_original else None))
    except OSError as failure:
        errors = []
        for target, backup in reversed(replaced):
            try:
                if backup is None:
                    target.unlink(missing_ok=True)
                else:
                    backup.replace(target)
            except OSError as error:
                action = f"restore {target} from {backup}" if backup else f"remove {target}"
                errors.append(f"Could not {action} ({error})")
        if errors:
            raise RollbackError(f"Incomplete rollback. Retained {stage}\n" + "\n".join(errors)) from failure
        raise


def build(output_root: Path = ROOT) -> None:
    """Read inputs and templates from this checkout and publish into output_root."""
    snapshot = load_snapshot()
    data, refs = load_dataset(snapshot)
    ranked, fit = rank_settings(data)
    stability = sensitivity(snapshot, ranked)
    rules = pd.read_excel(SUBSIDY_PATH, sheet_name="Subsidy Multipliers")
    plans = analyze_plans(ranked, rules)
    with staging_directory(output_root) as stage:
        output = stage / "outputs"
        output.mkdir()
        (stage / "docs").mkdir()
        write_dashboard(stage / "docs" / "index.html", ranked, fit, refs, plans, stability)
        write_api(output, ranked, fit, refs, snapshot, stability)
        write_plans(output, plans)
        for path, content in render_reports(ranked, fit, refs, plans, stability).items():
            (stage / path.name).write_text(content, encoding="utf8", newline="\n")
        publish(stage, output_root)


if __name__ == "__main__":
    build()
    print("Updated two workbooks, three charts, two Markdown reports and docs/index.html.")
