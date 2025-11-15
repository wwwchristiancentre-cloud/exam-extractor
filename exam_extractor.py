import google.generativeai as genai
import os
from PIL import Image
import docx
from tqdm import tqdm
import sys

# --- CONFIGURATION ---
# IMPORTANT: Paste your Google AI API Key here
# For better security, use environment variables in a real application
API_KEY = "AIzaSyCExQPtOwi7Ar_Cc62FsIM4jCHC-D3Ga-o"

# Configure the paths based on our project setup
IMAGE_FOLDER = "images"
OUTPUT_FOLDER = "output"
MARKDOWN_FOLDER = os.path.join(OUTPUT_FOLDER, "markdown_files")
FINAL_DOC_NAME = "final_exam.docx"

# --- END CONFIGURATION ---


def setup_directories():
    """Creates the necessary output directories if they don't exist."""
    os.makedirs(IMAGE_FOLDER, exist_ok=True)
    os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    os.makedirs(MARKDOWN_FOLDER, exist_ok=True)
    print("✓ Directories are set up.")

def get_gemini_response(image_path, prompt, max_retries=3, delay=2):
    """
    Sends an image and a prompt to Gemini 1.5 Pro and gets the text response.
    Retries on failure up to max_retries times.
    """
    import time

    for attempt in range(max_retries + 1):
        try:
            model = genai.GenerativeModel('gemini-2.5-flash')
            image = Image.open(image_path)
            response = model.generate_content([prompt, image])
            return response.text
        except Exception as e:
            if attempt < max_retries:
                tqdm.write(f"❌ Attempt {attempt + 1} failed for {os.path.basename(image_path)}: {e}. Retrying in {delay}s...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                print(f"\n❌ All retries failed for {os.path.basename(image_path)}: {e}")
                return None

def process_images():
    """
    Iterates through images, extracts text, and saves to individual markdown files.
    This is the core function with the stop-and-resume logic.
    """
    print(f"🔍 Looking for images in '{IMAGE_FOLDER}' directory...")

    # Get a list of supported image files and sort them
    image_files = sorted([
        f for f in os.listdir(IMAGE_FOLDER)
        if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    ])

    if not image_files:
        print(f"⚠️ No images found in '{IMAGE_FOLDER}'. Please add your exam images and run again.")
        return

    print(f"Found {len(image_files)} images to process.")

    # This is our custom prompt for the AI model
    extraction_prompt = """
    You are an expert academic transcriber. Your task is to accurately extract all handwritten text from the provided image of an exam paper.

    Instructions:
    1.  Transcribe the text exactly as it is written.
    2.  Preserve all question numbers, sub-parts (like a, b, i, ii), and formatting.
    3.  If there are multiple-choice options (A, B, C, D), list them clearly.
    4.  Use Markdown for basic formatting:
        - Use ## for main question headings (e.g., ## Question 1).
        - Use bold (`**text**`) for any emphasized words.
        - Use numbered or bulleted lists for questions and options.
    5.  If a word or section is completely illegible, please write `[ILLEGIBLE]` in its place.
    6.  Separate distinct questions with a double newline for clarity.
    """

    # Use tqdm for a progress bar
    for filename in tqdm(image_files, desc="Processing Images"):
        image_path = os.path.join(IMAGE_FOLDER, filename)

        # Create a name for the output markdown file
        markdown_filename = os.path.splitext(filename)[0] + ".md"
        markdown_path = os.path.join(MARKDOWN_FOLDER, markdown_filename)

        # --- THE STOP-AND-RESUME LOGIC ---
        # If the markdown file for this image already exists, we skip it.
        if os.path.exists(markdown_path):
            tqdm.write(f"↪️ Skipping '{filename}' - already processed.")
            continue

        # Process the image
        tqdm.write(f"🧠 Processing '{filename}'...")
        extracted_text = get_gemini_response(image_path, extraction_prompt)

        if extracted_text:
            # Save the extracted text to its own markdown file
            with open(markdown_path, 'w', encoding='utf-8') as f:
                f.write(extracted_text)
            tqdm.write(f"✅ Successfully saved text from '{filename}'")
        else:
            tqdm.write(f"⚠️ Failed to process '{filename}'. Will retry next time.")

    print("\n🎉 All images have been processed!")


def compile_to_word():
    """
    Gathers all markdown files and compiles them into a single Word document.
    """
    print("\n📄 Compiling all extracted texts into a Word document...")

    markdown_files = sorted([
        f for f in os.listdir(MARKDOWN_FOLDER) if f.endswith('.md')
    ])

    if not markdown_files:
        print("⚠️ No text files found to compile. Did the image processing step run correctly?")
        return

    doc = docx.Document()
    doc.add_heading('Extracted Exam Questions', level=0)

    for md_file in tqdm(markdown_files, desc="Compiling DOCX"):
        filename_base = os.path.splitext(md_file)[0]

        # Add a separator and heading for each image's content
        doc.add_heading(f"--- Content from: {filename_base} ---", level=2)

        md_path = os.path.join(MARKDOWN_FOLDER, md_file)
        with open(md_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Add the content to the document
        doc.add_paragraph(content)

        # Add a page break after each file's content to keep pages separate
        doc.add_page_break()

    final_doc_path = os.path.join(OUTPUT_FOLDER, FINAL_DOC_NAME)
    doc.save(final_doc_path)
    print(f"\n✨ Success! Final document saved to '{final_doc_path}'")


if __name__ == "__main__":
    # Configure the Gemini API client
    try:
        genai.configure(api_key=API_KEY)
    except Exception as e:
        print(f"❌ Critical Error: Failed to configure Gemini API. Is the API_KEY valid? Error: {e}")
        sys.exit(1) # Exit the script if API key is not configured

    setup_directories()
    process_images()
    compile_to_word()
