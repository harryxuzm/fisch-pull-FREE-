"""Read-only release discovery. Never downloads or executes update programs."""
import json
from pathlib import Path
import re
import urllib.request

MAX_RESPONSE = 1024 * 1024


def version_tuple(value):
    if not isinstance(value, str) or len(value) > 48:
        raise ValueError('Invalid release version.')
    if not re.fullmatch(r'v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)', value):
        raise ValueError('Use a stable version such as 1.0.1.')
    return tuple(map(int, value.lstrip('v').split('.')))


def valid_repository(value):
    return (isinstance(value, str)
            and re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?/[A-Za-z0-9_.-]{1,100}', value) is not None
            and value.split('/')[1] not in ('.', '..'))


def configured_repository():
    data = json.loads(Path(__file__).with_name('release_config.json').read_text(encoding='utf-8'))
    value = data.get('repository')
    return value if valid_repository(value) else None


def check_latest(repository, current, opener=urllib.request.urlopen):
    if not valid_repository(repository):
        raise ValueError('Release hosting is not configured yet.')
    request = urllib.request.Request(
        f'https://api.github.com/repos/{repository}/releases/latest',
        headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'FischPull/'+current},
    )
    with opener(request, timeout=10) as response:
        raw = response.read(MAX_RESPONSE+1)
    if len(raw) > MAX_RESPONSE:
        raise ValueError('Release response is too large.')
    release = json.loads(raw.decode('utf-8'))
    if release.get('draft') or release.get('prerelease'):
        raise ValueError('The release is not a stable public version.')
    latest = release.get('tag_name')
    newer = version_tuple(latest) > version_tuple(current)
    # Do not open an arbitrary URL returned by the server.
    return dict(version=latest.lstrip('v'), newer=newer,
                url=f'https://github.com/{repository}/releases/latest')
