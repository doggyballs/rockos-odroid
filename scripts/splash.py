"""Host-only splash composition; version identity comes from the packaged runtime."""
import hashlib
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIRECTORY = Path('/usr/share/fonts/truetype/dejavu')


def version_label(application):
    channel = application.get('channel', 'release')
    if channel == 'release':
        release = application.get('release', '')
        if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?', release):
            raise ValueError('Invalid splash release identity')
        return release
    if channel not in ('edge', 'commit'):
        raise ValueError('Unsupported splash application channel')
    commit = application.get('source_commit', '')
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('Splash commit identity must be a full pinned Git commit')
    return channel + ' · ' + commit[:12]


def compose(logo, application):
    """Return fixed RGB P6 bytes and independently recorded rendering inputs."""
    label = version_label(application)
    with Image.open(logo) as source:
        if source.size != (1024, 600) or source.mode != 'RGB':
            raise ValueError('Unsupported source splash image')
        canvas = source.copy()
    draw = ImageDraw.Draw(canvas)
    fonts = {}
    for text, filename, size, center_y, color in (
            ('EntropyLab', 'DejaVuSans-Bold.ttf', 42, 68, '#ffffff'),
            (label, 'DejaVuSans.ttf', 22, 531, '#b8bec8')):
        path = FONT_DIRECTORY / filename
        font = ImageFont.truetype(str(path), size)
        left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
        width, height = right - left, bottom - top
        if width > 920 or height > 60:
            raise ValueError('Splash lettering exceeds its reserved area')
        draw.text(((1024 - width) // 2 - left, center_y - height // 2 - top),
                  text, font=font, fill=color)
        fonts[filename] = hashlib.sha256(path.read_bytes()).hexdigest()
    pixels = b'P6\n1024 600\n255\n' + canvas.tobytes()
    from PIL import __version__ as pillow_version
    return pixels, {
        'label': label,
        'application': application,
        'pixel_sha256': hashlib.sha256(pixels).hexdigest(),
        'font_sha256': fonts,
        'pillow_version': pillow_version,
        'composer_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
