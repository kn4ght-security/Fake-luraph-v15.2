import random
import struct

# Luraph-style special dictionary tokens for common 4-byte patterns (like 0x00000000 -> 'z')
DEFAULT_SPECIAL_MAP = {
    b"\x00\x00\x00\x00": "z",
    b"\xff\xff\xff\xff": "y",
    b"\x01\x00\x00\x00": "x",
    b"\x02\x00\x00\x00": "w",
    b"\x03\x00\x00\x00": "{",
    b"\x04\x00\x00\x00": "|",
    b"\x05\x00\x00\x00": "}",
    b"\x06\x00\x00\x00": "~",
    b"\x00\x00\x00\x01": "!",
    b"\x20\x20\x20\x20": " ",
}

def encode_lph_stream(data: bytes, prefix: str = "LPH#", special_map: dict = None) -> str:
    """
    Encodes raw bytes into a Luraph-style Base85 stream with 4-byte dictionary shortcuts.
    Base85 alphabet uses ASCII 34 ('"') through 118 ('v') (85 printable characters, avoiding '!' and space
    which are reserved for special dictionary shortcuts).
    """
    if special_map is None:
        special_map = DEFAULT_SPECIAL_MAP

    # Pad data to multiple of 4 bytes
    orig_len = len(data)
    pad_len = (4 - (orig_len % 4)) % 4
    padded = data + (b"\x00" * pad_len)

    out = [prefix]
    for i in range(0, len(padded), 4):
        chunk = padded[i:i+4]
        if chunk in special_map:
            out.append(special_map[chunk])
        else:
            val = struct.unpack("<I", chunk)[0]
            chars = []
            for _ in range(5):
                rem = val % 85
                val //= 85
                chars.append(chr(rem + 34))
            # Big-endian order of base85 digits
            out.append("".join(reversed(chars)))

    return "".join(out)

def build_lua_decoder_table(special_map: dict) -> str:
    """
    Builds the Lua lookup table `z` that expands 1-char special tokens back into 5-char Base85 strings.
    """
    entries = []
    for raw_bytes, token in special_map.items():
        val = struct.unpack("<I", raw_bytes)[0]
        chars = []
        for _ in range(5):
            rem = val % 85
            val //= 85
            chars.append(chr(rem + 34))
        b85_5 = "".join(reversed(chars))
        escaped_b85 = b85_5.replace("\\", "\\\\").replace('"', '\\"')
        if token.isalpha():
            entries.append(f'{token}="{escaped_b85}"')
        else:
            escaped_tok = token.replace("\\", "\\\\").replace('"', '\\"')
            entries.append(f'["{escaped_tok}"]="{escaped_b85}"')
    return "{" + ",".join(entries) + "}"
