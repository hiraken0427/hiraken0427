"""Pack the four small Tokyo Night cards for README picture sources."""
from base64 import b64encode
from pathlib import Path

cards = Path("profile-summary-card-output/tokyonight")
images = [b64encode(next(cards.glob(f"{i}-*.svg")).read_bytes()).decode("ascii")
          for i in range(1, 5)]

for name, columns in (("wide", 2), ("narrow", 1)):
    width = 350 * columns - 10
    height = 210 * (len(images) // columns) - 10
    rows = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">']
    for index, image in enumerate(images):
        row, col = divmod(index, columns)
        rows.append(f'  <image x="{col * 350}" y="{row * 210}" width="340" height="200" '
                    f'href="data:image/svg+xml;base64,{image}"/>')
    rows.append("</svg>")
    (cards / f"stats-{name}.svg").write_text("\n".join(rows) + "\n", encoding="utf-8")
