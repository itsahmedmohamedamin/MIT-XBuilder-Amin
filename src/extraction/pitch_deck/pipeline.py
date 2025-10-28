import sys
import os.path
from typing import Tuple, Dict, List, Any

from PIL import Image

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__))))

from common.llm import PitchDeckTextFeatureExtractor
from combine_images import create_image_grid
from pitch_ocr import ocr_and_meta_pitch_images

from common.models import LlmType, FeatureSet, PitchPipelineConfiguration
from common.utils import BASE_PATH


def multi_model_extraction(
    images: list[Image.Image],
    llm_type: LlmType,
    full_analysis: bool = False,
    pipeline_configuration: PitchPipelineConfiguration = PitchPipelineConfiguration.OCRAndImages,
    c_id: str = None,
    use_rag: bool = False,
) -> FeatureSet:
    try:
        print("Starting OCR processing...")
        ocr_and_meta_pitch = ocr_and_meta_pitch_images(images)
        print("OCR processing completed")
    except Exception as e:
        print(f"Error in OCR processing: {str(e)}")
        raise Exception(f"OCR processing failed: {str(e)}")

    try:
        if pipeline_configuration == PitchPipelineConfiguration.OCROnly:
            text_data = str(ocr_and_meta_pitch)
            image = None
        elif pipeline_configuration == PitchPipelineConfiguration.ImagesOnly:
            text_data = None
            print("Creating image grid...")
            image = create_image_grid(images)
            print("Image grid created")
        elif pipeline_configuration == PitchPipelineConfiguration.OCRAndImages:
            text_data = str(ocr_and_meta_pitch)
            print("Creating image grid...")
            image = create_image_grid(images)
            print("Image grid created")
        else:
            text_data = None
            image = None
    except Exception as e:
        print(f"Error in image processing: {str(e)}")
        raise Exception(f"Image processing failed: {str(e)}")

    try:
        print("Initializing LLM feature extractor...")
        text_feature_extractor = PitchDeckTextFeatureExtractor(llm_type, use_rag=use_rag)
        print("LLM feature extractor initialized")
    except Exception as e:
        print(f"Error initializing LLM: {str(e)}")
        raise Exception(f"LLM initialization failed: {str(e)}")

    try:
        print("Starting LLM analysis...")
        pitch_deck_feature_set = text_feature_extractor.analyze(
            text_data, image, full_analysis
        )
        print("LLM analysis completed")
    except Exception as e:
        print(f"Error in LLM analysis: {str(e)}")
        raise Exception(f"LLM analysis failed: {str(e)}")

    if full_analysis:
        pitch_deck_feature_set.update({"ocr_meta_data": text_data})

    try:
        if (image is not None) and (full_analysis):
            image.save(os.path.join(BASE_PATH, "pitch_deck", "images", f"{c_id}.jpeg"))
    except:
        print("Save of image failed.")

    return pitch_deck_feature_set
