# THOR Network Monitor v1.0

A lightweight Python network monitoring tool.

## Features
- Internet connectivity check using TCP
- Network traffic upload and download monitoring
- Total bytes sent and received
- Network adapter status and link speed
- Active connection summary
- Network errors and packet drops
- Timestamped network reports

## Requirements
- Python 3.9 or newer
- psutil 5.9.0 or newer

## Installation
pip install psutil

## Run
python .\thor_network_monitor.py

## Menu
1. View Network Overview
2. Check Network Speed
3. View Network Interfaces
4. View Active Connections
5. Generate Network Report
6. Exit

## Technologies
Python, psutil, socket, pathlib, datetime

Note: Speed readings are based on one-second network traffic samples, not a full broadband speed test.

Project: THOR AI LAB
