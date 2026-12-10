# Installation Guide

## Requirements
- Windows computer
- Python 3.x
- Git
- Visual Studio Code

## Python Setup

Create a virtual environment:

    python -m venv .venv

Install dependencies:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt

Run the application:

    .\.venv\Scripts\python.exe main.py

## Windows Executable Build

Install PyInstaller:

    .\.venv\Scripts\python.exe -m pip install pyinstaller

Build the application:

    .\.venv\Scripts\python.exe -m PyInstaller --noconfirm "Hospital Management System.spec"

## Launch
Open the generated executable from the dist folder.

Keep the executable and supporting _internal folder together.

## Database Safety
Back up the database before rebuilding the application.

The Python and EXE versions may use separate databases.

## Verification
Local application execution was user-confirmed.
Compatibility on another computer remains unverified.
