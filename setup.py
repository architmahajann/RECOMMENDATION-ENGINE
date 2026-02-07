#!/usr/bin/env python
"""Setup script - minimal dependencies version without TensorFlow/PyTorch."""

import sys
import json

# Minimal setup verification
packages_needed = [
    'fastapi', 'uvicorn', 'pydantic', 'sqlalchemy', 'redis',
    'numpy', 'pandas', 'sklearn', 'nltk'
]

print("=" * 60)
print("E-Commerce Recommendation Engine - Setup Verification")
print("=" * 60)

missing = []
for package in packages_needed:
    try:
        __import__(package)
        print(f"✓ {package}")
    except ImportError:
        print(f"✗ {package} - MISSING")
        missing.append(package)

print("=" * 60)

if missing:
    print(f"\nMissing {len(missing)} package(s): {', '.join(missing)}")
    print("\nRun: pip install --user " + " ".join(missing))
    sys.exit(1)
else:
    print("\n✓ All core packages installed!")
    print("\nProject is ready to run in demo mode.")
    print("\nNext steps:")
    print("1. Copy .env.example to .env")
    print("2. Run: python demo_mode.py")
    print("\nFor production with databases:")
    print("1. Install PostgreSQL, MongoDB, Redis")
    print("2. Update .env with database credentials")
    print("3. Run: docker-compose up -d")
    sys.exit(0)
