#!/usr/bin/env python3
"""Check that USER can log in to maddy's submission port with PASSWORD_FILE.

Usage: check-smtp-login.py COMPOSE_DIR NETWORK USER PASSWORD_FILE
Exit status: 0 login works, 1 credentials rejected, 2 maddy not reachable.
"""
import json
import smtplib
import subprocess
import sys

compose_dir, network, user, password_file = sys.argv[1:5]

try:
    cid = subprocess.run(
        ["docker", "compose", "ps", "-q", "maddy"],
        cwd=compose_dir, capture_output=True, text=True, check=True,
    ).stdout.strip()
    info = subprocess.run(
        ["docker", "inspect", cid], capture_output=True, text=True, check=True,
    ).stdout
    ip = json.loads(info)[0]["NetworkSettings"]["Networks"][network]["IPAddress"]
except (subprocess.CalledProcessError, KeyError, IndexError, ValueError) as e:
    print(f"cannot find maddy container: {e}")
    sys.exit(2)

with open(password_file) as f:
    password = f.read().strip()

try:
    with smtplib.SMTP(ip, 587, timeout=10) as s:
        s.login(user, password)
except smtplib.SMTPAuthenticationError as e:
    print(f"login rejected: {e}")
    sys.exit(1)
except OSError as e:
    print(f"cannot connect to {ip}:587: {e}")
    sys.exit(2)
print("login ok")
