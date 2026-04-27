# Smart PDF Assistant

Mid-level mini project: not too basic, not too complex.

## Features
- Chat with one or more PDFs from terminal
- Returns best matching answer chunk
- Shows confidence score and source chunk number
- `/summary` for short document summary
- `/keywords` for top extracted keywords
- `/save` to export chat history

## Setup
```bash
cd "/Users/shresthjindal/Desktop/genai project /p1/smart_pdf_assistant"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run
```bash
python app.py --pdfs "/path/to/file1.pdf" "/path/to/file2.pdf"
```

## Fancy terminal mode (.sh animations)
```bash
chmod +x terminal_fx.sh run_with_fx.sh demo_fx.sh
./demo_fx.sh
./run_with_fx.sh "/absolute/path/to/your.pdf"
```

This adds colored startup banner, loading pulse, spinner, and typewriter-style messages before launching the assistant.

## In-chat commands
- `/summary`
- `/keywords`
- `/save`
- `/help`
- `/exit`

## Example
```bash
python app.py --pdfs "../drive-download-20260427T123544Z-3-001/sample.pdf"
```
