import argparse
import hashlib
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from .storage import ROOT, audit, check, engine_for, migrate


def snapshot(source: Path, destination: Path, *, restore: bool = False) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise FileExistsError(destination)
    manifest = (
        source.with_suffix(".sha256") if restore else destination.with_suffix(".sha256")
    )
    with TemporaryDirectory(dir=destination.parent) as folder:
        staged = Path(folder) / "copy.sqlite"
        if restore:
            import shutil

            shutil.copyfile(source, staged)
        else:
            with closing(
                sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
            ) as src:
                with closing(sqlite3.connect(staged)) as dst:
                    src.backup(dst)
        with staged.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if restore and manifest.read_text().strip() != digest:
            raise ValueError("Checksum mismatch")
        with closing(sqlite3.connect(staged)) as db:
            check(db)
        if not restore:
            with manifest.open("x") as out:
                out.write(digest)
        # Publish only a verified snapshot. Hard links cannot replace existing files.
        destination.hardlink_to(staged)
    engine = engine_for(destination if restore else source)
    try:
        with engine.begin() as conn:
            audit(conn, "operator", "restore" if restore else "backup", digest)
    finally:
        engine.dispose()
    return digest


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["migrate", "backup", "restore"])
    parser.add_argument("--database", type=Path, default=ROOT / "data" / "local.sqlite")
    parser.add_argument("--snapshot", type=Path)
    args = parser.parse_args()
    if args.action == "migrate":
        migrate(args.database)
    elif not args.snapshot or args.snapshot.suffix != ".sqlite":
        parser.error("Specify --snapshot PATH.sqlite")
    elif args.action == "backup":
        print(snapshot(args.database, args.snapshot))
    else:
        print(snapshot(args.snapshot, args.database, restore=True))


if __name__ == "__main__":
    main()
