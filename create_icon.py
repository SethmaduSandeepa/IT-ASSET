#!/usr/bin/env python3
"""Create professional app icon for IT Asset Manager"""

from PIL import Image, ImageDraw

# Create a professional app icon based on business analytics theme
# Blue background with analytics bars, checkmark, and growth arrow

width, height = 256, 256
image = Image.new('RGB', (width, height), color='#1E3A8A')  # Deep blue
draw = ImageDraw.Draw(image, 'RGBA')

# Draw analytics bars (yellow to cyan gradient)
bar_y_start = 140
bar_width = 20
colors = ['#FCD34D', '#A78BFA', '#67E8F9', '#06B6D4']  # yellow, purple, cyan
x_positions = [40, 80, 120, 160]

for i, (x, color) in enumerate(zip(x_positions, colors)):
    bar_h = 30 + (i * 20)
    draw.rectangle([x, bar_y_start - bar_h, x + bar_width, bar_y_start], 
                   fill=color, outline='white', width=2)

# Draw curved trend line (green arrow)
trend_points = [
    (30, 160), (50, 140), (70, 120), (90, 100), 
    (110, 85), (130, 75), (150, 60), (170, 50)
]
for i in range(len(trend_points) - 1):
    p1 = trend_points[i]
    p2 = trend_points[i + 1]
    draw.line([p1, p2], fill='#4ADE80', width=6)

# Draw arrow head (pointing up-right)
arrow_x, arrow_y = 180, 40
arrow_size = 20
draw.polygon([
    (arrow_x, arrow_y),
    (arrow_x - arrow_size, arrow_y + arrow_size),
    (arrow_x - 10, arrow_y + 5)
], fill='#4ADE80', outline='white', width=2)

# Draw white checkmark on left
check_x, check_y = 80, 80
draw.line([(check_x - 15, check_y + 5), (check_x - 5, check_y + 15)], 
          fill='white', width=6)
draw.line([(check_x - 5, check_y + 15), (check_x + 15, check_y - 10)], 
          fill='white', width=6)

# Save as PNG
image.save('app_icon.png')
print("✓ Created: app_icon.png (256x256)")

# Convert to ICO (multiple sizes)
sizes = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
ico_images = []

for size in sizes:
    resized = image.resize(size, Image.Resampling.LANCZOS)
    ico_images.append(resized)

# Save as ICO
ico_images[0].save('icon.ico', format='ICO', sizes=sizes)
print("✓ Created: icon.ico (multi-resolution)")

print("\n✓ Icons ready for use!")
print("  - app_icon.png: 256x256 PNG preview")
print("  - icon.ico: Multi-resolution ICO for Windows")
