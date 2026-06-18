# Password Hashing Utility

Status: active rebuild.

This project used to describe reversible password "encryption." It has been rebuilt as a small, safe password hashing utility using PBKDF2-HMAC-SHA256 from Python's standard library.

## What It Does

- Creates salted password hash records.
- Verifies passwords without storing or recovering the original secret.
- Uses constant-time comparison for verification.
- Runs without third-party dependencies.

## Quick Start

```bash
python main.py hash
python main.py verify "pbkdf2_sha256$390000$..." 
```

You can also pass the password as an argument for local testing:

```bash
python main.py hash "correct horse battery staple"
```

## Security Notes

Password hashing is not encryption. A secure password store should keep only hash records, never plaintext passwords. For production systems, consider Argon2id or bcrypt through a mature authentication framework.

## Testing

```bash
python -m unittest discover -s tests
```
