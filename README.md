# Sudoku

A Sudoku game built with Python, Flask, HTML, CSS and JavaScript. The application runs in a web browser or as a standalone Windows desktop app.

## Features

- Four difficulty levels: Easy, Medium, Hard and Expert
- Randomly generated puzzles with unique solutions
- Keyboard and mouse controls
- Pencil notes and matching-number highlighting
- Hints, solution checking and reset
- Timer with automatic completion detection
- Confetti animation when a sudoku is completed
- Backtracking algorithm for sudoku generation and solving
- Standalone Windows desktop version

## Screenshot
<p align="center">
  <img src="screenshots/sudoku.png" alt="Sudoku application" width="400">
</p>

## Technologies

Python · Flask · JavaScript · HTML · CSS · pywebview · PyInstaller

## Run Locally

Install the dependencies:

```bash
pip install -r requirements.txt
```

Start the web version:

```bash
python app.py
```

Or launch the desktop version:

```bash
python desktop.py
```

## Windows App

Build a standalone Windows executable using PyInstaller:

```bash 
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Sudoku --add-data "templates;templates" --add-data "static;static" desktop.py
```

The executable will be available at dist/Sudoku.exe.

## Project

Developed as a personal programming portfolio project to practice Python algorithms, Flask backend development and interactive web interfaces. 
