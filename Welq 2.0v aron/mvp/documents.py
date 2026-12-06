"""Bounded synthetic document ingestion, without extraction or clinical interpretation."""
from io import BytesIO
from pathlib import Path
from urllib.parse import unquote
import warnings
from PIL import Image
from pypdf import PdfReader

MAX_FILE_BYTES = 4 * 1024 * 1024
TYPES = {'.pdf': 'application/pdf', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
         '.mp4': 'video/mp4'}
# Marcas ISO BMFF de MP4 aceptadas (excluye QuickTime 'qt  ' y otros contenedores).
MP4_BRANDS = {b'isom', b'iso2', b'iso4', b'iso5', b'iso6', b'mp41', b'mp42', b'avc1'}


def _check_mp4(data):
    """Validación estructural mínima de MP4 (no decodifica el video).

    Recorre las cajas de primer nivel: tamaños acotados y dentro del archivo,
    'ftyp' primero con una marca MP4 conocida y una caja 'moov' presente.
    """
    if len(data) < 16 or data[4:8] != b'ftyp' or data[8:12] not in MP4_BRANDS:
        raise ValueError()
    offset, seen = 0, set()
    for _ in range(256):  # límite de cajas: evita recorridos patológicos
        if offset == len(data):
            break
        if len(data) - offset < 8:
            raise ValueError()
        size, kind = int.from_bytes(data[offset:offset + 4], 'big'), data[offset + 4:offset + 8]
        if size == 1:  # tamaño extendido de 64 bits
            if len(data) - offset < 16:
                raise ValueError()
            size = int.from_bytes(data[offset + 8:offset + 16], 'big')
            if size < 16:
                raise ValueError()
        elif size == 0:  # la caja llega hasta el final del archivo
            size = len(data) - offset
        if size < 8 or offset + size > len(data):
            raise ValueError()
        seen.add(kind)
        offset += size
    else:
        raise ValueError()
    if b'moov' not in seen:
        raise ValueError()


def validate_document(name, content_type, data):
    name = unquote(name or '')
    if not name or len(name) > 120 or any(ord(c) < 32 for c in name) or '/' in name or '\\' in name:
        raise ValueError('INVALID_FILE_NAME')
    extension = Path(name).suffix.lower()
    if extension not in TYPES or content_type != TYPES[extension]:
        raise ValueError('UNSUPPORTED_FILE_TYPE')
    if not data:
        raise ValueError('EMPTY_FILE')
    try:
        if extension == '.pdf':
            if not data.startswith(b'%PDF-'):
                raise ValueError()
            pdf = PdfReader(BytesIO(data), strict=True)
            if pdf.is_encrypted or not 1 <= len(pdf.pages) <= 100:
                raise ValueError()
        elif extension == '.mp4':
            _check_mp4(data)
        elif extension in ('.png', '.jpg', '.jpeg'):
            with warnings.catch_warnings():
                warnings.simplefilter('error', Image.DecompressionBombWarning)
                with Image.open(BytesIO(data)) as image:
                    if image.format != ('PNG' if extension == '.png' else 'JPEG'):
                        raise ValueError()
                    if image.width * image.height > 25_000_000:
                        raise ValueError()
                    image.verify()
        else:  # tipo en TYPES sin validación de contenido propia: nunca se acepta sin revisar
            raise ValueError()
    except Exception as error:
        raise ValueError('INVALID_DOCUMENT') from error
    return name, TYPES[extension]
