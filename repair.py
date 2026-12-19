import logging
import os
from pathlib import Path
import shutil
import subprocess
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

import_map = Path(os.environ["IMPORT_MAP"])
book_drop = Path(os.environ["BOOK_DROP"])
ebook_convert = os.environ.get("EBOOK_CONVERT", "ebook-convert")
check_interval = int(os.environ.get("CHECK_INTERVAL", "300"))


def process_file(source: Path) -> None:
    if source.name.startswith("repaired_"):
        return

    filename = source.name
    temporary_file = import_map / f"repaired_{filename}"
    destination = book_drop / filename

    logger.info("Repairing: %s", filename)

    try:
        subprocess.run(
            [ebook_convert, str(source), str(temporary_file)],
            check=True,
        )

        # Replace an existing destination, as the PowerShell -Force did.
        destination.unlink(missing_ok=True)
        shutil.move(str(temporary_file), str(destination))
        source.unlink()

        logger.info("Repaired and moved to BookDrop: %s", filename)
    except subprocess.CalledProcessError:
        logger.exception("Calibre conversion failed for %s", filename)
    except OSError:
        logger.exception("File operation failed for %s", filename)


while True:
    try:
        for source in import_map.glob("*.epub"):
            process_file(source)

        logger.info("Folder check complete; next check in 5 minutes")
    except OSError:
        logger.exception("Could not access the cleanup folder")

    time.sleep(check_interval)
