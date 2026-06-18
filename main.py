"""Small password hashing CLI built on Python's standard library.

This replaces the old reversible "password encryption" demo with password
hashing, which is the right primitive for storing passwords.
"""

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import hmac
import secrets
import sys


ALGORITHM = "pbkdf2_sha256"
DEFAULT_ITERATIONS = 390_000
SALT_BYTES = 16


def _b64encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64decode(value: str) -> bytes:
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode(value + padding)


def hash_password(
    password: str,
    *,
    iterations: int = DEFAULT_ITERATIONS,
    salt: bytes | None = None,
) -> str:
    if not password:
        raise ValueError("Password must not be empty.")
    if iterations < 100_000:
        raise ValueError("Iterations must be at least 100000.")

    salt = salt or secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"{ALGORITHM}${iterations}${_b64encode(salt)}${_b64encode(digest)}"


def verify_password(password: str, record: str) -> bool:
    try:
        algorithm, iterations_text, salt_text, digest_text = record.split("$", 3)
        iterations = int(iterations_text)
    except ValueError:
        return False

    if algorithm != ALGORITHM or iterations < 100_000:
        return False

    salt = _b64decode(salt_text)
    expected = _b64decode(digest_text)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


def _read_password(value: str | None, prompt: str) -> str:
    return value if value is not None else getpass.getpass(prompt)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hash and verify passwords safely.")
    subcommands = parser.add_subparsers(dest="command", required=True)

    hash_parser = subcommands.add_parser("hash", help="Create a password hash record.")
    hash_parser.add_argument("password", nargs="?", help="Password. Omit to prompt securely.")
    hash_parser.add_argument(
        "--iterations",
        type=int,
        default=DEFAULT_ITERATIONS,
        help=f"PBKDF2 iterations. Default: {DEFAULT_ITERATIONS}.",
    )

    verify_parser = subcommands.add_parser("verify", help="Verify a password hash record.")
    verify_parser.add_argument("record", help="Hash record created by the hash command.")
    verify_parser.add_argument("password", nargs="?", help="Password. Omit to prompt securely.")

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "hash":
        password = _read_password(args.password, "Password: ")
        print(hash_password(password, iterations=args.iterations))
        return 0

    if args.command == "verify":
        password = _read_password(args.password, "Password: ")
        if verify_password(password, args.record):
            print("Password verified.")
            return 0
        print("Password did not match.", file=sys.stderr)
        return 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
