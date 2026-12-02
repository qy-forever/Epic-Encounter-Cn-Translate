"""Read the DOS2 DE resource formats used by the unpacked EE files."""

from io import BytesIO
from pathlib import Path
from struct import iter_unpack, pack, unpack
from xml.etree import ElementTree
from zlib import compress, crc32


def read(stream, size):
    data = stream.read(size)
    if len(data) != size:
        raise ValueError("Truncated resource")
    return data


def number(stream, size=4):
    return int.from_bytes(read(stream, size), "little")


def string(stream, length, encoding="utf-8"):
    return read(stream, length).decode(encoding, errors="replace").rstrip("\0")


def sized_string(stream, width=1):
    return string(stream, number(stream) * width, "utf-16-le" if width == 2 else "utf-8")


def lsb_localization(path):
    # DOS2 LSB static string table, region offsets and translated attributes.
    with path.open("rb") as stream:
        magic, size, endian = unpack("<III", read(stream, 12))
        if magic != 0x40000000 or size != path.stat().st_size or endian:
            raise ValueError(f"Unsupported DOS2 LSB header: {path}")
        stream.seek(40)
        names = {}
        for _ in range(number(stream)):
            name = sized_string(stream)
            names[number(stream)] = name
        regions = [unpack("<II", read(stream, 8))[1] for _ in range(number(stream))]

        def nodes():
            node, attributes, children = unpack("<III", read(stream, 12))
            values = {}
            for _ in range(attributes):
                attr, kind = unpack("<II", read(stream, 8))
                if kind in {20, 21, 22, 23}:
                    values[names[attr]] = sized_string(stream)
                elif kind in {29, 30}:
                    values[names[attr]] = sized_string(stream, 2)
                elif kind == 28:
                    values[names[attr]] = (sized_string(stream), sized_string(stream))
                elif kind == 25:
                    read(stream, number(stream))
                else:
                    widths = {0: 0, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 8,
                              8: 8, 9: 12, 10: 16, 11: 8, 12: 12, 13: 16, 14: 16,
                              15: 36, 16: 48, 17: 48, 18: 64, 19: 1, 24: 8, 26: 8,
                              27: 1, 31: 16, 32: 8}
                    if kind not in widths:
                        raise ValueError(f"Unsupported LSB attribute {kind}: {path}")
                    read(stream, widths[kind])
            if names[node] == "TranslatedStringKey" and "UUID" in values and "Content" in values:
                yield values["UUID"], values["Content"]
            for _ in range(children):
                yield from nodes()

        for offset in regions:
            stream.seek(offset)
            yield from nodes()


def lsf_items(path):
    # shortcut: EE ships uncompressed DOS2 DE v3 templates, use LSLib for other LSF variants.
    with path.open("rb") as stream:
        if read(stream, 8) != b"LSOF\x03\0\0\0":
            raise ValueError(f"Unsupported DOS2 LSF header: {path}")
        (_, names_size, names_z, nodes_size, nodes_z, attrs_size, attrs_z,
         values_size, values_z, flags, layout) = unpack("<11I", read(stream, 44))
        if any((names_z, nodes_z, attrs_z, values_z, flags)) or layout != 1:
            raise ValueError(f"Unsupported compressed or non-adjacent LSF template: {path}")
        names = BytesIO(read(stream, names_size))
        table = [[string(names, number(names, 2)) for _ in range(number(names, 2))]
                 for _ in range(number(names))]
        nodes = list(iter_unpack("<Iiii", read(stream, nodes_size)))
        attrs = list(iter_unpack("<IIiI", read(stream, attrs_size)))
        values = read(stream, values_size)

    for _, _, _, index in nodes:
        item = {}
        visited = set()
        while index != -1:
            if index in visited or not 0 <= index < len(attrs):
                raise ValueError(f"Invalid LSF attribute chain: {path}")
            visited.add(index)
            name, kind_size, index, offset = attrs[index]
            key = table[name >> 16][name & 0xffff]
            if key in {"Stats", "Icon", "DisplayName", "Name"}:
                value = BytesIO(values[offset:offset + (kind_size >> 6)])
                kind = kind_size & 63
                if kind == 28:
                    item[key] = (sized_string(value), sized_string(value))
                elif kind in {20, 21, 22, 23}:
                    item[key] = string(value, kind_size >> 6)
        if str(item.get("Stats", "")).startswith("AMER_UNI_"):
            yield item


def read_icon_dds(dds):
    source = dds.read_bytes()
    if len(source) < 128 or source[:4] != b"DDS " or source[84:88] not in {b"DXT3", b"DXT5"}:
        raise ValueError(f"Unsupported DDS icon texture: {dds}")
    height, width = unpack("<II", source[12:20])
    if not width or not height or width % 4 or height % 4:
        raise ValueError(f"Unsupported DDS icon dimensions: {dds}")
    if len(source) < 128 + width * height:
        raise ValueError(f"Truncated DDS icon texture: {dds}")
    return source, width, height


def dds_tile_png(source, width, x0, y0, x1, y1):
    explicit_alpha = source[84:88] == b"DXT3"
    tile_width, tile_height = x1 - x0, y1 - y0
    pixels = bytearray(tile_width * tile_height * 4)
    for by in range(y0 // 4, (y1 + 3) // 4):
        for bx in range(x0 // 4, (x1 + 3) // 4):
            offset = 128 + (by * (width // 4) + bx) * 16
            if explicit_alpha:
                alpha = range(0, 256, 17)
                alpha_bits = 4
                alpha_indices = int.from_bytes(source[offset:offset + 8], "little")
            else:
                a, b = source[offset:offset + 2]
                alpha = [a, b] + ([(a * (7 - i) + b * i) // 7 for i in range(1, 7)] if a > b
                                  else [(a * (5 - i) + b * i) // 5 for i in range(1, 5)] + [0, 255])
                alpha_bits = 3
                alpha_indices = int.from_bytes(source[offset + 2:offset + 8], "little")
            alpha_mask = (1 << alpha_bits) - 1
            c0, c1, color_indices = unpack("<HHI", source[offset + 8:offset + 16])
            colors = [((c >> 11) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31)
                      for c in (c0, c1)]
            colors += [tuple((p * (3 - i) + q * i) // 3 for p, q in zip(*colors[:2])) for i in (1, 2)]
            for py in range(4):
                for px in range(4):
                    x, y = bx * 4 + px, by * 4 + py
                    if x0 <= x < x1 and y0 <= y < y1:
                        i = py * 4 + px
                        opacity = alpha[(alpha_indices >> (i * alpha_bits)) & alpha_mask]
                        rgba = (*colors[(color_indices >> (i * 2)) & 3], opacity)
                        pos = ((y - y0) * tile_width + x - x0) * 4
                        pixels[pos:pos + 4] = bytes(rgba)

    def chunk(kind, data):
        return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))

    stride = tile_width * 4
    rows = b"".join(b"\0" + pixels[i:i + stride] for i in range(0, len(pixels), stride))
    header = pack(">IIBBBBB", tile_width, tile_height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", compress(rows)) + chunk(b"IEND", b"")


def dds_icon(dds):
    source, width, height = read_icon_dds(dds)
    return dds_tile_png(source, width, 0, 0, width, height)


def atlas_icons(dds: Path, index: Path, keys):
    """Yield PNGs for the named tiles in the game's icon atlas."""
    source, width, height = read_icon_dds(dds)

    for node in ElementTree.parse(index).findall(".//node[@id='IconUV']"):
        fields = {attr.attrib["id"]: attr.attrib["value"] for attr in node}
        name = fields["MapKey"]
        if name not in keys:
            continue
        x0 = int(float(fields["U1"]) * width)
        y0 = int(float(fields["V1"]) * height)
        x1 = round(float(fields["U2"]) * width + 0.5)
        y1 = round(float(fields["V2"]) * height + 0.5)
        if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
            raise ValueError(f"Invalid tile bounds: {name}")
        yield name, dds_tile_png(source, width, x0, y0, x1, y1)
