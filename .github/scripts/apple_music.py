"""Render a borderless Last.fm card using the widget as an isolated SVG image."""
from base64 import b64encode
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
from xml.sax.saxutils import quoteattr

URL = ("https://lastfm-recently-played.jeffreyca.workers.dev/svg?"
       "user=hiraken0427&count=1&header=0&profile=off&width=287&time=0"
       "&theme=transparent&text_color=c0caf5&artist_color=9aa5ce&accent_color=fa4664")


def render(data):
    image = ElementTree.fromstring(data)
    label = image.get('aria-label', '')
    if (image.tag != '{http://www.w3.org/2000/svg}svg'
            or image.get('viewBox') != '0 0 287 56'
            or not label.startswith(('Last played: ', 'Scrobbling now: '))):
        print(f"::error::Unexpected widget dimensions {image.get('viewBox')!r}, label {label[:80]!r}")
        raise ValueError('No valid track received. Keeping the previous card.')
    encoded = b64encode(data).decode('ascii')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="287" height="56" viewBox="0 0 287 56" role="img" aria-label={quoteattr(label)}>
  <rect width="287" height="56" rx="8" fill="#1a1b26"/>
  <image width="287" height="56" href="data:image/svg+xml;base64,{encoded}"/>
</svg>
'''


if __name__ == '__main__':
    request = Request(URL, headers={"User-Agent": "hiraken0427-profile-card/1.0", "Accept": "image/svg+xml"})
    with urlopen(request, timeout=30) as response:
        card = render(response.read(2_000_000))
    Path('apple-music.svg').write_text(card, encoding='utf-8')
