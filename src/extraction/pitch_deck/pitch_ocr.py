import pytesseract
import os

# Configure Tesseract path
tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = tesseract_path


def ocr_and_meta_pitch_images(images):
    try:
        print("working on OCR...")
        ocr_results = {"slides": {}, "overall": {}}
        len_deck = 0
        total_words = 0

        for image in images:
            try:
                len_deck += 1
                print(f"Processing slide {len_deck}...")
                text = pytesseract.image_to_string(image)
                word_count = len(text.split())
                ocr_results["slides"][f"slide_{len_deck}"] = {
                    "text": text,
                    "word_count": word_count,
                }
                total_words += word_count
                print(f"Slide {len_deck} processed successfully")
            except Exception as e:
                print(f"Error processing slide {len_deck}: {str(e)}")
                raise Exception(f"OCR failed on slide {len_deck}: {str(e)}")

        if len_deck > 0:
            average_words_per_page = total_words / len_deck
        else:
            average_words_per_page = 0

        ocr_results["overall"] = {
            "total_words": total_words,
            "average_words_per_page": average_words_per_page,
            "page_count": len_deck,
        }

        print("OCR processing completed successfully")
        return ocr_results
    except Exception as e:
        print(f"ERROR in ocr_and_meta_pitch_images: {str(e)}")
        import traceback
        traceback.print_exc()
        raise
