# PDF Squeeze

PDF Squeeze is a Python application designed to compress PDF files efficiently, reducing their size while maintaining quality. This tool is ideal for users who need to optimize PDF documents for sharing, storage, or web use.

## Features
- Compress PDF files to reduce file size
- Simple and user-friendly interface
- Fast processing with minimal quality loss
- Easy to use: just select your PDF and compress

## Project Structure
```
PDF Squeeze/
├── __init__.py
├── build.py
├── compressor.py
├── main.py
├── assets/
│   ├── fonts/
│   └── icons/
```
# PDF Squeeze

PDF Squeeze compresses PDF files with minimal quality loss so they are easier to share and store.

Features
- Lossy and conservative compression depending on selected settings
- Batch processing support (via script)
- Cross-platform: runs with Python 3.7+

Project layout
```
__init__.py
build.py          # build helpers
compressor.py     # core compression logic
main.py           # CLI / entrypoint
assets/           # fonts, icons, other static assets
```

Requirements
- Python 3.7 or newer
- See `requirements.txt` for exact dependencies (e.g. PyPDF2, Pillow)

Installation
1. Clone this repository:

   git clone <repo-url>
   cd "PDF Squeeze"

2. (Recommended) Create and activate a virtual environment:

   python -m venv .venv
   .venv\Scripts\activate   # Windows

3. Install dependencies:

   pip install -r requirements.txt

Running
- From source:

  python main.py

- To build a standalone executable (optional):

  python build.py

Usage
- Launch `main.py` and use the GUI.
- Use `compressor.py` programmatically if you need to integrate compression into other scripts.

Contributing
- Bug reports and pull requests are welcome. Please open issues for discussion before large changes.

License
- MIT License — see the `LICENSE` file if present.