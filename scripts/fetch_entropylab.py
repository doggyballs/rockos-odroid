#!/usr/bin/env python3
"""Fetch pinned EntropyLab bytes; never execute or open the downloaded application."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "entropylab-release.json"
ARTIFACTS = ROOT / "artifacts"
ASSETS = ("entropylab.html", "SHA256SUMS.txt", "SHA256SUMS.asc", "KEYS")


class VerificationError(Exception):
    """A download must not be published."""


def load_release():
    release = json.loads(CONFIG.read_text(encoding="utf-8"))
    expected_assets = dict(zip(
        ("html_asset", "manifest_asset", "signature_asset", "keys_asset"), ASSETS
    ))
    if release.get("schema_version") != 1 or any(
        release.get(key) != value for key, value in expected_assets.items()
    ):
        raise VerificationError("unsupported release configuration or asset names")
    if not re.fullmatch(r"[0-9a-f]{64}", release.get("html_sha256", "")):
        raise VerificationError("invalid configured HTML SHA-256")
    if not re.fullmatch(r"[0-9a-f]{40}", release.get("source_commit", "")):
        raise VerificationError("invalid configured source commit")
    fingerprints = release.get("published_primary_fingerprints", [])
    if not fingerprints or any(
        not re.fullmatch(r"[0-9A-F]{40}", fingerprint)
        for fingerprint in fingerprints
    ):
        raise VerificationError("invalid configured signer fingerprints")
    return release


def validate_base_url(value):
    parsed = urllib.parse.urlsplit(value)
    if parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise VerificationError("asset base URL must not contain credentials, query, or fragment")
    if parsed.scheme == "https" and parsed.hostname:
        return value.rstrip("/")
    if parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1"):
        return value.rstrip("/")
    if parsed.scheme == "file" and parsed.netloc in ("", "localhost") and parsed.path.startswith("/"):
        return value.rstrip("/")
    raise VerificationError("use HTTPS, a loopback HTTP fixture, or an absolute file:// fixture URL")


def download(base_url, name, destination):
    request = urllib.request.Request(
        base_url + "/" + name,
        headers={"User-Agent": "rockos-odroid-release-fetch/1", "Accept-Encoding": "identity"},
    )
    limit = 16 * 1024 * 1024 if name == ASSETS[0] else 1024 * 1024
    total = 0
    digest = hashlib.sha256()
    with urllib.request.urlopen(request, timeout=60) as response, destination.open("xb") as output:
        if base_url.startswith("https://") and not response.geturl().startswith("https://"):
            raise VerificationError("refusing a non-HTTPS download redirect")
        while True:
            chunk = response.read(128 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > limit:
                raise VerificationError("asset exceeds download size limit: " + name)
            output.write(chunk)
            digest.update(chunk)
        output.flush()
        os.fsync(output.fileno())
    if total == 0:
        raise VerificationError("empty release asset: " + name)
    return digest.hexdigest()


def verify_manifest(path, digest):
    entries = {}
    for line in path.read_text(encoding="ascii").splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64}) [ *](.+)", line)
        if not match or match[2] in entries:
            raise VerificationError("malformed checksum manifest or duplicate filename")
        entries[match[2]] = match[1].lower()
    if entries.get(ASSETS[0]) != digest:
        raise VerificationError("published manifest does not match the pinned HTML digest")


def verify_signatures(stage, expected_fingerprints):
    gpg = shutil.which("gpg")
    if not gpg:
        raise VerificationError("--gpg required needs GnuPG installed; verification was not skipped")
    # Temporary homedir and --no-options isolate the user's keys, trust and config.
    with tempfile.TemporaryDirectory(prefix="entropylab-gpg-") as temporary:
        home = Path(temporary)
        home.chmod(0o700)
        command = [
            gpg, "--no-options", "--homedir", str(home), "--batch", "--no-tty",
            "--no-auto-key-retrieve", "--auto-key-locate", "clear",
        ]
        imported = subprocess.run(
            command + ["--import", str(stage / ASSETS[3])],
            capture_output=True, timeout=60, check=False,
        )
        if imported.returncode:
            raise VerificationError("GnuPG could not import the release KEYS into its isolated keyring")
        checked = subprocess.run(
            command + ["--status-fd", "1", "--verify", str(stage / ASSETS[2]), str(stage / ASSETS[1])],
            capture_output=True, timeout=60, check=False,
        )
        signers = set()
        invalid = False
        rejected = {"BADSIG", "ERRSIG", "EXPSIG", "EXPKEYSIG", "REVKEYSIG", "NO_PUBKEY", "FAILURE"}
        for line in checked.stdout.decode("utf-8", errors="replace").splitlines():
            fields = line.split()
            if len(fields) < 2 or fields[0] != "[GNUPG:]":
                continue
            if fields[1] in rejected:
                invalid = True
            if fields[1] == "VALIDSIG" and len(fields) >= 11:
                signing = fields[2]
                primary = fields[11] if len(fields) >= 12 else signing
                signers.add((primary, signing))
        if checked.returncode or invalid or not signers:
            raise VerificationError("GnuPG rejected the detached manifest signatures")
        if {primary for primary, _ in signers} != set(expected_fingerprints):
            raise VerificationError("verified primary signers do not match all configured published fingerprints")
        return [
            {"primary_fingerprint": primary, "signing_fingerprint": signing}
            for primary, signing in sorted(signers)
        ]


def fetch(args):
    release = load_release()
    base_url = validate_base_url(args.base_url or release["asset_base_url"])
    output = (args.output_dir or ARTIFACTS / "entropylab" / release["release"]).resolve()
    # All outputs, including fixtures, remain under the gitignored artifact tree.
    try:
        output.relative_to(ARTIFACTS.resolve())
    except ValueError as error:
        raise VerificationError("--output-dir must be inside " + str(ARTIFACTS)) from error
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".fetch-", dir=output) as temporary:
        stage = Path(temporary)
        digests = {name: download(base_url, name, stage / name) for name in ASSETS}
        digest = digests[ASSETS[0]]
        if digest != release["html_sha256"]:
            raise VerificationError("HTML SHA-256 does not match the repository pin")
        verify_manifest(stage / ASSETS[1], digest)
        signers = verify_signatures(stage, release["published_primary_fingerprints"]) if args.gpg == "required" else []
        # Publish only after every requested check succeeds. HTML is replaced last
        # on the same filesystem, so readers never observe partial HTML bytes.
        for name in ASSETS[1:] + ASSETS[:1]:
            os.replace(stage / name, output / name)
    return {
        "release": release["release"],
        "source_commit_pin": release["source_commit"],
        "source_commit_verified": False,
        "html": str(output / ASSETS[0]),
        "html_sha256": digest,
        "manifest_verified": True,
        "gpg_verification": "verified" if args.gpg == "required" else "explicitly_skipped",
        "verified_signers": signers,
        "keys_independently_authenticated": False,
        "key_authentication": release["key_authentication"],
        "asset_base_url": base_url,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--gpg", choices=("required", "skip"), required=True,
        help="explicitly require all published signatures, or explicitly skip signature verification",
    )
    parser.add_argument(
        "--output-dir", type=Path,
        help="destination within repository artifacts/ (default: artifacts/entropylab/v1.0.0)",
    )
    parser.add_argument(
        "--base-url", help="asset directory URL; fixture override never changes the pinned HTML digest",
    )
    args = parser.parse_args()
    try:
        report = fetch(args)
    except (VerificationError, OSError, ValueError, KeyError, TypeError,
            urllib.error.URLError, subprocess.SubprocessError) as error:
        print("fetch_entropylab: " + str(error), file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
