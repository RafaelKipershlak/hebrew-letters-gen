import os
import sys
from PIL import Image, ImageDraw, ImageFont

# --- Environment Setup ---

BASE_PATH = os.getcwd()

# --- Constants & Paths ---
FONTS_DIR = os.path.join(BASE_PATH, "fonts")
OUTPUT_DIR = os.path.join(BASE_PATH, "dataset")

# Standard image size for the dataset (64x64 pixels)
IMAGE_SIZE = (64, 64)

# String containing all Hebrew characters to generate
HEBREW_CHARS = "אבגדהוזחטיכלמנסעפצקרשתךםןףץ"

# Ensure output directory exists; create it if missing
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)
    print(f"Created output directory: {OUTPUT_DIR}")
else:
    print(f"Output directory already exists: {OUTPUT_DIR}")


# --- Helper Functions ---

def get_font_list():
    """
    Scans the fonts directory and returns a list of full paths to valid font files.
    """
    font_files = []
    try:
        # Get all files in the fonts directory
        all_files = os.listdir(FONTS_DIR)
    except FileNotFoundError:
        print(f"Error reading fonts directory: {FONTS_DIR}")
        return []

    # Filter files to include only .ttf or .otf formats
    for filename in all_files:
        if filename.endswith(('.ttf', '.otf')):
            full_path = os.path.join(FONTS_DIR, filename)
            font_files.append(full_path)

    return font_files


def create_single_image(letter, font_path, filename):
    """
    Generates a single image of a centered Hebrew letter.
    Args:
        letter: The character to draw.
        font_path: Full path to the font file.
        filename: The name of the file to save.
    Returns:
        True if successful, False otherwise.
    """
    try:
        # 1. Create a blank white canvas (Grayscale 'L', 64x64, White=255)
        image = Image.new('L', IMAGE_SIZE, color=255)
        
        # 2. Load the font (Size 48 leaves room for padding in a 64px image)
        image_font = ImageFont.truetype(font_path, size=48)
        
        # 3. Calculate Text Dimensions & Bounding Box
        # getbbox returns (left, top, right, bottom) relative to the anchor
        (left, top, right, bottom) = image_font.getbbox(letter)
        letter_width = right - left
        letter_height = bottom - top
        
        # 4. Calculate Center Position
        # First, find the mathematical center of the image for the text box
        start_pos_x = (IMAGE_SIZE[0] - letter_width) // 2
        start_pos_y = (IMAGE_SIZE[1] - letter_height) // 2 

        # 5. Apply Offset Correction
        # Subtract 'left' and 'top' to account for the font's internal whitespace/margins.
        # This ensures the visible pixels are perfectly centered.
        actual_x = start_pos_x - left
        actual_y = start_pos_y - top
        
        # 6. Draw the text
        draw = ImageDraw.Draw(image)
        draw.text((actual_x, actual_y), letter, font=image_font, fill=0) # fill=0 is Black

        # 7. Save the file
        save_path = os.path.join(OUTPUT_DIR, filename)
        image.save(save_path)

        return True

    except Exception as e:
        print(f"Error with {filename}: {e}")
        return False


def gen_dataset():
    """
    Main Loop: Iterates through all fonts and characters to generate the dataset.
    Handles 'Smart Resume' by skipping existing files.
    """
    fonts = get_font_list()
    counter = 0
    skipped = 0
    
    print(f"Starting generation with {len(fonts)} fonts...")
    
    # Outer loop: Iterate over each font file
    for font_path in fonts:
        # Extract clean font name (e.g., 'Arial.ttf' -> 'Arial')
        font_name = os.path.basename(font_path).split('.')[0]
        
        # Inner loop: Iterate over each Hebrew character
        for char in HEBREW_CHARS:
            
            # Generate unique filename using ASCII code to avoid encoding issues
            # Format: [FontName]_[CharCode].png
            char_code = ord(char)
            filename = f"{font_name}_{char_code}.png"

            full_path = os.path.join(OUTPUT_DIR, filename)

            # Smart Resume: Check if file already exists
            if os.path.exists(full_path):
                skipped += 1
                continue # Skip to next character

            # Generate and save the image
            if create_single_image(char, font_path, filename):
                counter += 1

        print(f"Finished processing font: {font_name}")
        
    print(f"Done! Created {counter} new images (Skipped {skipped} existing).")

# --- Entry Point ---
# Ensures gen_dataset runs only if the script is executed directly
if __name__ == "__main__":
    gen_dataset()
