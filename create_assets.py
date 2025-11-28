
from PIL import Image, ImageDraw, ImageFont

def create_assets():
    # --- Create Icon from Logo ---
    logo_img = Image.open("logo.png")
    logo_img.save("icon.ico", sizes=[(32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

if __name__ == "__main__":
    create_assets()
