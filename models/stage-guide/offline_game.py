"""Serve the optional, release-verified NeuroSurge Lite ZIP on its own loopback origin."""

from contextlib import ExitStack, contextmanager, suppress
from functools import partial
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import os
from pathlib import Path, PurePosixPath
from re import fullmatch
from shutil import copyfileobj
import sys
from tempfile import TemporaryFile, gettempdir
from threading import Lock, Thread
from urllib.parse import quote, unquote, urlsplit
from zipfile import ZipFile


PREFIX = 'NeuroSurge Lite/'
ENTRY = 'scene/example/preview.html'
SETUP = '/stages/simple.html#neurosurge-offline'
STUDY_DIRS = {'scene/src/joint/' + name for name in ('grasp', 'birdsong', 'movement', 'movement/phone', 'movement/bends', 'grips', 'fingers', 'paths', 'cues', 'glove', 'untimed-hand', 'grasp-load', 'camera-contact', 'pressure-pad')}
MIME = {
    '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
    '.mjs': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8',
    '.json': 'application/json; charset=utf-8', '.obj': 'text/plain; charset=utf-8',
    '.txt': 'text/plain; charset=utf-8', '.md': 'text/markdown; charset=utf-8',
    '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp',
    '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.wasm': 'application/wasm',
    '.mp4': 'video/mp4', '.glb': 'model/gltf-binary', '.bin': 'application/octet-stream',
}
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
       "img-src 'self' data: blob:; connect-src 'self'; worker-src 'self' blob:; object-src 'none'; "
       "base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
WORKER_CSP = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; "
              "object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
POSE_FRAME_CSP = ("default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; connect-src 'self'; "
                  "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'self'")


class GameHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, archive, prefix=PREFIX, **kwargs):
        self.archive = archive
        self.prefix = prefix
        super().__init__(*args, **kwargs)

    def do_GET(self):
        self.send_file(body=True)

    def do_HEAD(self):
        self.send_file(body=False)

    def send_file(self, body):
        port = self.server.server_port
        if self.headers.get('Host') not in (f'127.0.0.1:{port}', f'localhost:{port}'):
            self.send_error(403)
            return
        request = urlsplit(self.path)
        path = unquote(request.path)
        if request.netloc or not path.startswith('/') or '\\' in path or any(
                p.startswith('.') for p in path.split('/')):
            self.send_error(404)
            return
        member = path[1:] + ('index.html' if path.endswith('/') else '')
        try:
            entry = self.archive.getinfo(self.prefix + member)
        except KeyError:
            if self.prefix + member + '/index.html' in self.archive.NameToInfo:
                self.send_response(301)
                self.send_header('Location', quote(path, safe='/') + '/' + (('?' + request.query) if request.query else ''))
                self.send_header('Content-Length', '0')
                self.end_headers()
            else:
                self.send_error(404)
            return
        playable = member in (ENTRY, 'movement-mirror.html')
        wasm_worker = fullmatch(r'scene/src/camera/(?:pose-worker|hand-crop-worker)(?:-[0-9a-f]{64})?\.js', member)
        wasm_worker = wasm_worker or member == 'scene/voice-offline/voice-worker.js'
        pose_frame = fullmatch(r'scene/src/camera/pose-frame(?:-[0-9a-f]{64})?\.html', member) is not None
        if wasm_worker:
            policy = WORKER_CSP
        elif pose_frame:
            policy = POSE_FRAME_CSP
        else:
            policy = CSP
        if member == ENTRY:
            policy = policy.replace("script-src 'self'", "script-src 'self' 'wasm-unsafe-eval'")
        name = PurePosixPath(member)
        study = (
            str(name.parent) in STUDY_DIRS and name.name in ('index.html','simple.html','technical.html','credits.html')
        ) or member in ('scene/src/joint/grasp-load/sources.html', 'scene/src/joint/fingers/recurrence.html', 'scene/src/joint/fingers/partial.html', 'scene/src/joint/fingers/range.html')
        if study:
            policy = policy.replace("frame-ancestors 'none'", "frame-ancestors 'self'")
        if playable or member == 'scene/src/joint/camera-contact/index.html':
            policy += "; media-src 'self' blob:"
        allowed = '(self)' if playable else '()'
        tag = f'"{entry.CRC:08x}-{entry.file_size:x}"'
        fresh = tag in [value.strip() for value in self.headers.get('If-None-Match', '').split(',')]
        self.send_response(304 if fresh else 200)
        self.send_header('Content-Security-Policy', policy)
        self.send_header('Permissions-Policy', f'camera={allowed}, microphone={allowed}, geolocation=(), usb=(), serial=()')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN' if study or pose_frame else 'DENY')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('ETag', tag)
        if not fresh:
            name = PurePosixPath(member)
            mime = ('text/plain; charset=utf-8' if name.name in ('LICENSE', 'SHA256SUMS', 'NOTICE', 'README')
                    else MIME.get(name.suffix.lower(), 'application/octet-stream'))
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(entry.file_size))
        self.end_headers()
        if body and not fresh:
            with self.archive.open(entry) as stream:
                try:
                    copyfileobj(stream, self.wfile, length=128 * 1024)
                except (BrokenPipeError, ConnectionResetError):
                    pass


def snapshot_directories():
    """Prefer disk over a memory-backed temporary mount on Linux."""
    try:
        directories = [Path(gettempdir())]
    except OSError:
        directories = []
    directories.extend(Path(os.environ[key]) for key in ('TMPDIR', 'TEMP', 'TMP')
                       if os.environ.get(key))
    if os.name == 'posix':
        directories.extend([Path('/var/tmp'), Path('/tmp')])
    elif os.environ.get('LOCALAPPDATA'):
        directories.append(Path(os.environ['LOCALAPPDATA']) / 'Temp')
    if sys.platform != 'linux':
        return [(d, False) for d in dict.fromkeys(directories)]
    cache = os.environ.get('XDG_CACHE_HOME')
    if not cache and os.environ.get('HOME'):
        cache = Path(os.environ['HOME']) / '.cache'
    if cache:
        directories.append(Path(cache))
    directories = list(dict.fromkeys(directories))
    try:
        with open('/proc/self/mountinfo', encoding='utf-8', errors='surrogateescape') as mounts:
            ram = {line.split()[2] for line in mounts
                   if line.partition(' - ')[2].split()[0] in ('tmpfs', 'ramfs')}
    except OSError:
        # /var/tmp conventionally persists on disk even when /tmp is in RAM.
        preferred = [Path('/var/tmp')] + [d for d in directories if d != Path('/var/tmp')]
        return [(d, False) for d in preferred]
    disk, memory = [], []
    for directory in directories:
        try:
            device = directory.stat().st_dev
        except OSError:
            continue
        (memory if f'{os.major(device)}:{os.minor(device)}' in ram else disk).append(directory)
    return [(d, True) for d in disk] + [(d, False) for d in memory]


def copy_snapshot(source, target, size):
    digest = sha256()
    remaining = size + 1
    while remaining:
        chunk = source.read(min(256 * 1024, remaining))
        if not chunk:
            break
        target.write(chunk)
        digest.update(chunk)
        remaining -= len(chunk)
    target.seek(0)
    return size + 1 - remaining, digest.hexdigest()


def game_snapshot(path, size, accepted):
    """Copy and verify the same bytes. The caller owns the returned private stream."""
    with path.open('rb') as source:
        for directory, disk_backed in snapshot_directories():
            try:
                snapshot = TemporaryFile(dir=directory)
            except OSError:
                continue
            try:
                identity = copy_snapshot(source, snapshot, size)
                if disk_backed and identity in accepted and hasattr(os, 'POSIX_FADV_DONTNEED'):
                    # Drop the verified copy's clean pages before drawing the game.
                    os.fdatasync(snapshot.fileno())
                    with suppress(OSError):
                        os.posix_fadvise(snapshot.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
                return snapshot, identity
            except OSError:
                # A full temporary volume can fail on flush, including during close.
                with suppress(OSError):
                    snapshot.close()
                source.seek(0)
            except BaseException:
                snapshot.close()
                raise
        # Retain playback on read-only systems after exhausting temporary storage.
        snapshot = BytesIO()
        try:
            return snapshot, copy_snapshot(source, snapshot, size)
        except BaseException:
            snapshot.close()
            raise


def verified_archive(root, config, lifetime):
    """Prefer the current verified archive anywhere in the two recognised locations."""
    current = config['bytes'], config['sha256']
    earlier = {(v['bytes'], v['sha256']) for v in config.get('compatible_archives', ())}
    accepted = earlier | {current}
    known_sizes = {n for n, _ in accepted}
    fallback = SETUP
    compatible = None
    for directory in (root, root.parent):
        path = directory / config['filename']
        try:
            size = path.stat().st_size
            if size not in known_sizes:
                fallback = '/stages/simple.html#game-edition'
                continue
            snapshot, identity = game_snapshot(path, size, accepted)
        except FileNotFoundError:
            continue
        except OSError:
            fallback = '/stages/simple.html#game-edition'
            continue
        if identity == current:
            if compatible is not None:
                compatible.close()
            return lifetime.enter_context(snapshot), fallback
        if identity in earlier and compatible is None:
            compatible = lifetime.enter_context(snapshot)
        else:
            snapshot.close()
            if identity not in earlier:
                fallback = '/stages/simple.html#game-edition'
    return compatible, fallback


@contextmanager
def optional_game(root, config):
    """Use a verified game beside the launcher or beside its folder, if supplied."""
    with ExitStack() as lifetime:
        snapshot, fallback = verified_archive(root, config, lifetime)
        if snapshot is None:
            yield fallback
            return
        archive = lifetime.enter_context(ZipFile(snapshot))
        prefixes = [p for p in (PREFIX, 'NeuroSurge-Lite/') if p + ENTRY in archive.NameToInfo]
        if len(prefixes) != 1:
            yield '/stages/simple.html#game-edition'
            return
        try:
            server = ThreadingHTTPServer(('127.0.0.1', 0), partial(GameHandler, archive=archive, prefix=prefixes[0]))
        except OSError:
            yield '/stages/simple.html#game-launch'
            return
        with server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield f'http://127.0.0.1:{server.server_port}/{ENTRY}?edition=lite'
            finally:
                server.shutdown()
                thread.join()


@contextmanager
def lazy_optional_game(root, config):
    """Keep a running game while letting setup failures be retried."""
    lock = Lock()
    target = None
    closed = False
    lifetime = ExitStack()

    def resolve(launch):
        nonlocal target
        with lock:
            if closed:
                return SETUP
            if target is not None:
                return target
            if not launch:
                return SETUP
            with ExitStack() as attempt:
                address = attempt.enter_context(optional_game(root, config))
                if address.startswith('http://127.0.0.1:'):
                    lifetime.enter_context(attempt.pop_all())
                    target = address
                return address

    try:
        yield resolve
    finally:
        with lock:
            closed = True
            lifetime.close()
