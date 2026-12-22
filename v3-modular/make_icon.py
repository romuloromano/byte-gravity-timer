from PIL import Image, ImageDraw

size = 256
img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

pad = 20
draw.rounded_rectangle(
    [pad, pad, size - pad, size - pad],
    radius=44,
    fill=(18, 24, 36, 255),
    outline=(34, 197, 94, 255),
    width=12,
)

ring_pad = 64
draw.ellipse(
    [ring_pad, ring_pad, size - ring_pad, size - ring_pad],
    outline=(255, 255, 255, 45),
    width=14,
)
draw.arc(
    [ring_pad, ring_pad, size - ring_pad, size - ring_pad],
    start=-90,
    end=195,
    fill=(34, 197, 94, 255),
    width=14,
)

c = size // 2
r = 18
draw.ellipse([c - r, c - r, c + r, c + r], fill=(34, 197, 94, 255))

img.save(
    "cube.ico",
    format="ICO",
    sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
)
print("cube.ico gerado com sucesso!")
