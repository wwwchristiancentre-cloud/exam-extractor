# Exam Extractor

A Python script that uses Google's Gemini AI to extract handwritten text from exam question images and compile them into a formatted Word document.

## Features

- **AI-Powered OCR**: Uses Google Gemini 1.5 Pro for accurate handwritten text extraction
- **Stop-and-Resume**: Robust error handling with intelligent retry logic and progress tracking
- **Batch Processing**: Handles multiple images automatically
- **Markdown Output**: Intermediate outputs saved as markdown for easy review
- **Word Compilation**: Final output compiled into a professional DOCX file
- **Progress Bars**: Real-time progress tracking with tqdm

## Prerequisites

- Python 3.8 or higher
- Google AI API Key (from [Google AI Studio](https://aistudio.google.com/app/apikey))

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/exam-extractor.git
cd exam-extractor
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Place your handwritten exam images (PNG, JPG, JPEG, WEBP) in the `images/` folder

2. Edit `exam_extractor.py` and replace `"YOUR_GOOGLE_AI_API_KEY"` with your actual API key

3. Run the script:
```bash
python exam_extractor.py
```

4. Find your compiled exam questions in `output/final_exam.docx`

## How It Works

- **Processing**: Each image is sent to Gemini AI with a specialized prompt for academic transcription
- **Retry Logic**: Failed API calls are retried up to 3 times with exponential backoff
- **Resume Feature**: If interrupted, re-running the script resumes from the last successfully processed image
- **Compilation**: All extracted text is combined into a single Word document with page breaks

## Project Structure

```
exam-extractor/
├── images/              # Place your exam images here
├── output/
│   ├── markdown_files/  # Intermediate extracted text files
│   └── final_exam.docx  # Final compiled document
├── exam_extractor.py    # Main script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Requirements

See `requirements.txt`:

```
google-generativeai
python-docx
Pillow
tqdm
```

## Error Handling

- Individual image failures don't stop the batch process
- Failed images are retried in subsequent runs
- Clear error messages and progress updates
- Handles API rate limits and network issues gracefully

## Security Note

Keep your Google AI API key private. Never commit it to version control. Consider using environment variables for production use.

## License

MIT License
