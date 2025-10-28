import os.path
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time
import io
from PIL import Image

from common.utils import BASE_PATH


def get_screenshots_for_urls(urls: set[str]) -> (list[Image], list[str]):
    def compress_image(img, max_size_kb=500):
        # Convert max_size_kb to bytes
        max_size_bytes = max_size_kb * 1024

        # Convert image to RGB if not already
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        # Initial quality setting
        quality = 85

        # Buffer to hold image data
        img_buffer = io.BytesIO()

        # Save the image with initial quality
        img.save(img_buffer, format="JPEG", quality=quality)
        file_size = img_buffer.tell()

        # Reduce quality until the file size is below the threshold
        while file_size > max_size_bytes and quality > 10:
            img_buffer = io.BytesIO()  # Reset buffer
            quality -= 5
            img.save(img_buffer, format="JPEG", quality=quality)
            file_size = img_buffer.tell()

        # Reload the image from the buffer to return the compressed image
        img_buffer.seek(0)
        compressed_img = Image.open(img_buffer)

        print(f"Final file size: {file_size / 1024:.2f} KB")
        print(f"Final quality: {quality}")

        return compressed_img

    print("Taking Screenshots of Website...")

    # Set up Chrome options
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run in headless mode
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--proxy-server='direct://'")
    chrome_options.add_argument("--proxy-bypass-list=*")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--no-sandbox")

    # Use webdriver-manager to automatically download and use the right ChromeDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    images = []
    image_paths = []

    for url in urls:

        file_path = Path(
            os.path.join(
                BASE_PATH,
                "way_back_machine",
                "screenshots",
                f"{url.replace('/', 'slash')}.jpeg",
            )
        )

        if file_path.is_file():
            print("Screenshot found, taking archived one.")
            images.append(Image.open(file_path))
            image_paths.append(str(file_path))
            continue

        # Open the URL
        driver.get(url)

        # Wait for the page to load
        time.sleep(2)  # You can adjust this value as needed

        # Get the total height of the page
        total_height = driver.execute_script("return document.body.scrollHeight")

        # Set window size to the total height
        driver.set_window_size(1920, total_height)

        screenshot = driver.get_screenshot_as_png()
        image = Image.open(io.BytesIO(screenshot))
        image_compressed = compress_image(image)

        image_path = os.path.join(
            BASE_PATH,
            "way_back_machine",
            "screenshots",
            f"{url.replace('/', 'slash')}.jpeg",
        )

        images.append(image_compressed)
        image_paths.append(image_path)
        image_compressed.save(image_path)

    driver.quit()

    return images, image_paths
