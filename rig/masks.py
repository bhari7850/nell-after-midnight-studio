"""Keep the character silhouette opaque, with transparent exterior only."""
from PIL import Image, ImageDraw

PORTRAITS = {"neutral", "scared", "shocked", "sad", "grin"}

def opaque_character(image, portrait=False):
    image = image.convert("RGBA")
    alpha = image.getchannel("A")
    core = alpha.point(lambda a: 255 if a >= 128 else 0)
    if portrait:
        # The source portraits are cropped across the torso; seal the open hem
        # before filling enclosed holes in the dark hoodie.
        row = core.crop((0, core.height-1, core.width, core.height))
        bounds = row.getbbox()
        if bounds:
            ImageDraw.Draw(core).line((bounds[0], core.height-1, bounds[2]-1, core.height-1), fill=255)
    outside = Image.new("L", (core.width+2, core.height+2), 0)
    outside.paste(core, (1,1))
    ImageDraw.floodfill(outside, (0,0), 128)
    filled = outside.crop((1,1,core.width+1,core.height+1)).point(lambda a: 0 if a == 128 else 255)
    image.putalpha(filled)
    return image
