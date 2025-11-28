
from PIL import Image, ImageDraw, ImageFont

def create_assets():
    # --- Create Main Logo (256x256) ---
    logo_size = (256, 256)
    logo_bg_color = (70, 130, 180)  # Steel Blue
    logo_text_color = (255, 255, 255) # White

    logo_img = Image.new('RGB', logo_size, color=logo_bg_color)
    draw = ImageDraw.Draw(logo_img)

    try:
        font = ImageFont.truetype("arial.ttf", 120)
    except IOError:
        font = ImageFont.load_default()

    draw.text((logo_size[0]/2, logo_size[1]/2), "WCE", font=font, fill=logo_text_color, anchor="mm")

    logo_img.save("logo.png")
    logo_img.save("icon.ico", sizes=[(32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # --- Create Small Logo for About Page (64x64) ---
    small_logo_size = (64, 64)
    small_logo_img = Image.new('RGB', small_logo_size, color=logo_bg_color)
    draw = ImageDraw.Draw(small_logo_img)

    try:
        small_font = ImageFont.truetype("arial.ttf", 32)
    except IOError:
        small_font = ImageFont.load_default()

    draw.text((small_logo_size[0]/2, small_logo_size[1]/2), "WCE", font=small_font, fill=logo_text_color, anchor="mm")

    small_logo_img.save("logo_small.png")

if __name__ == "__main__":
    create_assets()
