# THOR Duplicate File Finder v1.0

A lightweight Python utility for detecting duplicate files using SHA-256.

## Features
- Scans files recursively inside the test_files directory.
- Groups files by size before calculating hashes.
- Uses SHA-256 to identify identical files.
- Displays duplicate groups and file locations.
- Calculates potentially wasted storage.
- Generates timestamped scan reports.
- Does not modify or delete files.

## Requirements
- Python 3.9 or newer
- No external packages required

## Run
python .\thor_duplicate_finder.py

## Menu
1. Scan for duplicate files
2. Exit

## Technologies
Python, hashlib, pathlib, datetime

Project: THOR AI LAB
