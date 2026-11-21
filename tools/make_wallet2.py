#!/usr/bin/env python3
"""Build a Solana keypair JSON (64-number array) from a base58 secret key.

Reads the base58 secret key from stdin, derives the public address from the
last 32 bytes, and checks it against the expected address given as argv[1].
Writes the keypair JSON with mode 600 only if the address matches.
Prints only the derived address and the match result - never the secret.
"""
import sys, json, os

ALPHABET = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

def b58decode(s):
    n = 0
    for c in s:
        n = n * 58 + ALPHABET.index(c)
    pad = len(s) - len(s.lstrip('1'))
    b = n.to_bytes((n.bit_length() + 7) // 8, 'big') if n else b''
    return b'\x00' * pad + b

def b58encode(b):
    n = int.from_bytes(b, 'big')
    s = ''
    while n:
        n, r = divmod(n, 58)
        s = ALPHABET[r] + s
    pad = len(b) - len(b.lstrip(b'\x00'))
    return '1' * pad + s

key_b58 = sys.stdin.read().strip()
claimed = sys.argv[1]
outdir = os.path.expanduser(sys.argv[2]) if len(sys.argv) > 2 else os.path.expanduser('~/workspace/makefun/kilo-wallet')
secret = b58decode(key_b58)
if len(secret) != 64:
    print(f"ERROR: secret key must decode to 64 bytes, got {len(secret)}")
    sys.exit(2)
addr = b58encode(secret[32:])
print("derived address:", addr)
print("match:", addr == claimed)
if addr != claimed:
    sys.exit(3)
os.makedirs(outdir, exist_ok=True)
path = os.path.join(outdir, 'wallet.json')
with open(path, 'w') as f:
    json.dump(list(secret), f)
os.chmod(path, 0o600)
print("wallet file written:", path)
