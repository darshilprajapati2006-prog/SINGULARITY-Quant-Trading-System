
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import time
from pathlib import Path
from urllib.parse import urlparse

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFEST = PROJECT_ROOT / "data/manifests/download_manifest.csv"
RAW_DIR = PROJECT_ROOT / "data/raw"
REPORT_DIR = PROJECT_ROOT / "data/metadata"

ALLOWED_HOSTS = {
    # Add only hosts authorized by your data provider.
}

HEADERS = {
    "User-Agent": "SINGULARITY-Research-Data-Pipeline/1.0"
}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def download_file(
    session: requests.Session,
    url: str,
    destination: Path,
    retries: int = 3
) -> dict:

    parsed = urlparse(url)

    if parsed.scheme != "https":
        raise ValueError("Only HTTPS download URLs are permitted.")

    if parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError(
            f"Unapproved download host: {parsed.hostname}. "
            "Verify provider authorization first."
        )

    destination.parent.mkdir(parents=True, exist_ok=True)

    for attempt in range(1, retries + 1):
        temporary = destination.with_suffix(
            destination.suffix + ".part"
        )

        try:
            logger.info(
                "Downloading %s (attempt %s/%s)",
                destination.name,
                attempt,
                retries
            )

            with session.get(
                url,
                stream=True,
                timeout=(15, 120),
                headers=HEADERS
            ) as response:

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" in content_type:
                    raise ValueError(
                        "Provider returned HTML instead of a data file."
                    )

                with temporary.open("wb") as output:
                    for chunk in response.iter_content(
                        chunk_size=1024 * 1024
                    ):
                        if chunk:
                            output.write(chunk)

            if temporary.stat().st_size == 0:
                raise ValueError("Downloaded file is empty.")

            temporary.replace(destination)

            return {
                "status": "success",
                "filename": destination.name,
                "size_bytes": destination.stat().st_size,
                "sha256": sha256_file(destination)
            }

        except Exception as error:
            temporary.unlink(missing_ok=True)

            logger.warning("Attempt failed: %s", error)

            if attempt == retries:
                return {
                    "status": "failed",
                    "filename": destination.name,
                    "error": str(error)
                }

            time.sleep(attempt * 2)

    raise RuntimeError("Unexpected download failure")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--manifest",
        type=Path,
        default=MANIFEST
    )
    args = parser.parse_args()

    if not args.manifest.exists():
        raise FileNotFoundError(args.manifest)

    results = []

    with requests.Session() as session:
        with args.manifest.open(
            newline="",
            encoding="utf-8"
        ) as file:

            reader = csv.DictReader(file)

            required = {"date", "source", "url", "filename"}

            if not required.issubset(reader.fieldnames or []):
                raise ValueError(
                    f"Manifest must contain: {sorted(required)}"
                )

            for row in reader:
                filename = Path(row["filename"]).name

                if not filename:
                    raise ValueError("Invalid filename.")

                date_folder = row["date"].strip()
                source = row["source"].strip().lower()

                destination = (
                    RAW_DIR / source / date_folder[:4] / filename
                )

                result = download_file(
                    session,
                    row["url"].strip(),
                    destination
                )

                result["date"] = date_folder
                result["source"] = source
                results.append(result)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = REPORT_DIR / "download_report.json"

    report_path.write_text(
        json.dumps(results, indent=4),
        encoding="utf-8"
    )

    successful = sum(
        item["status"] == "success" for item in results
    )

    failed = len(results) - successful

    logger.info(
        "Download complete: %s successful, %s failed",
        successful,
        failed
    )

    logger.info("Report saved to %s", report_path)


if __name__ == "__main__":
    main()
