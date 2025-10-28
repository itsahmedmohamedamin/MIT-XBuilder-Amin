from PIL import Image, ImageOps
import os
import math


def create_image_grid(images: list[Image.Image]) -> Image.Image | None:
    num_images = len(images)

    # Handle the case where there are no images
    if num_images == 0:
        print(f"No images found. Skipping...")
        return None
    else:
        print(f"{num_images} found. Creating One Pager...")

    # Calculate the number of rows and columns based on the square root of the number of images
    cols = int(math.ceil(math.sqrt(num_images)))
    rows = int(math.ceil(num_images / cols))

    # Define the size of each image in the grid (including the frame)
    frame_width = 2  # Width of the pink frame
    max_dimension = 800 - 2 * frame_width  # Adjust as needed for the desired resolution

    # Resize images and calculate grid dimensions
    resized_images = []
    for img in images:
        img.thumbnail((max_dimension, max_dimension), Image.LANCZOS)
        resized_images.append(img)

    # Calculate the actual size of the grid canvas
    max_image_width = max(img.width for img in resized_images)
    max_image_height = max(img.height for img in resized_images)
    grid_width = cols * (max_image_width + 2 * frame_width)
    grid_height = rows * (max_image_height + 2 * frame_width)

    # Create a blank canvas for the grid
    grid = Image.new("RGB", (grid_width, grid_height), "pink")

    # Add the images to the grid with minimal pink background
    idx = 0
    for img in resized_images:
        # Create a new image with a pink background to serve as the frame
        framed_img = Image.new(
            "RGB", (img.width + 2 * frame_width, img.height + 2 * frame_width), "pink"
        )

        # Calculate the position to paste the resized image onto the frame
        paste_position = (frame_width, frame_width)

        # Paste the resized image onto the frame
        framed_img.paste(img, paste_position)

        # Calculate the position to paste the framed image onto the grid
        col = idx % cols
        row = idx // cols
        grid.paste(
            framed_img,
            (
                col * (max_image_width + 2 * frame_width),
                row * (max_image_height + 2 * frame_width),
            ),
        )
        idx += 1

    return grid


def save_grid_image(grid: Image.Image, folder: str, filename: str) -> None:
    # Create the folder if it doesn't exist
    if not os.path.exists(folder):
        os.makedirs(folder)

    # Define the full path to save the image
    path = os.path.join(folder, filename)

    # Save the image
    grid.save(path)
    print(f"Grid image saved to {path}")
