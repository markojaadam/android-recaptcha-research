"""Bounded, read-only inspection of historical VM and protocol evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import struct
import sys


def digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def vm_header(path: pathlib.Path) -> dict:
    data = path.read_bytes()
    if len(data) < 12 or len(data) > 4_000_000:
        raise ValueError("VM image must be between 12 and 4,000,000 bytes")
    magic, version, transform = struct.unpack_from("<III", data)
    return {"length": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "magic": f"0x{magic:08x}", "format": f"0x{version:08x}",
            "transform_parameter": f"0x{transform:08x}",
            "compatible_with_documented_build": magic == 0x0005C7A6 and version == 0x04B518E1}


def read_varint(data: bytes, pos: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 70, 7):
        if pos >= len(data):
            raise ValueError("truncated varint")
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7f) << shift
        if not byte & 0x80:
            return value, pos
    raise ValueError("varint exceeds 10 bytes")


def protobuf_fields(data: bytes) -> list[dict]:
    if len(data) > 4_000_000:
        raise ValueError("protobuf input exceeds size bound")
    fields = []
    pos = 0
    while pos < len(data):
        start = pos
        tag, pos = read_varint(data, pos)
        number, wire = tag >> 3, tag & 7
        if number == 0 or wire not in (0, 1, 2, 5):
            raise ValueError(f"invalid field at offset {start}: number={number}, wire={wire}")
        if wire == 0:
            _, pos = read_varint(data, pos)
        elif wire == 1:
            pos += 8
        elif wire == 5:
            pos += 4
        else:
            size, pos = read_varint(data, pos)
            if size > 4_000_000:
                raise ValueError("length-delimited field exceeds size bound")
            pos += size
        if pos > len(data):
            raise ValueError(f"truncated field at offset {start}")
        fields.append({"number": number, "wire": wire, "offset": start, "length": pos-start})
    return fields


def isa_summary(path: pathlib.Path, semantic_path: pathlib.Path) -> dict:
    catalog = json.loads(path.read_text())
    semantics = json.loads(semantic_path.read_text())
    entries = catalog["entries"]
    variants = semantics["variants"]
    selectors = [e["selector"] for e in entries]
    mapped = sorted(s for v in variants for s in v["selectors"])
    return {"catalog_sha256": digest(path), "semantics_sha256": digest(semantic_path),
            "selector_count": len(selectors), "variant_count": len(variants),
            "selectors_unique": len(set(selectors)) == len(selectors),
            "selector_range_complete": sorted(selectors) == list(range(-89, 0)),
            "semantic_selector_coverage": mapped == sorted(selectors),
            "mnemonics": sorted(set(v["mnemonic"] for v in variants))}


def host_log_summary(path: pathlib.Path) -> dict:
    counts = {}
    methods = set()
    invocations = []
    sequence = []
    for line in path.read_text(errors="replace").splitlines():
        if not line.startswith("[VMHOST] {"):
            continue
        event = json.loads(line[len("[VMHOST] "):])
        kind = event.get("type", "unknown")
        counts[kind] = counts.get(kind, 0) + 1
        if "sequence" in event:
            sequence.append(event["sequence"])
        if kind == "invocation_start":
            invocations.append({"method": event.get("method"), "entry_pc": event.get("entry_pc")})
        if kind == "host_call":
            methods.add(json.dumps(event.get("method"), sort_keys=True))
    return {"sha256": digest(path), "event_counts": counts,
            "invocations": invocations, "unique_method_descriptors": len(methods),
            "sequence_monotonic": sequence == sorted(sequence) and len(sequence) == len(set(sequence))}


def first_difference(a: pathlib.Path, b: pathlib.Path) -> dict:
    left, right = a.read_bytes(), b.read_bytes()
    index = next((i for i, (x, y) in enumerate(zip(left, right)) if x != y), None)
    if index is None and len(left) != len(right):
        index = min(len(left), len(right))
    return {"left_length": len(left), "right_length": len(right),
            "left_sha256": hashlib.sha256(left).hexdigest(),
            "right_sha256": hashlib.sha256(right).hexdigest(),
            "equal": index is None, "first_difference_offset": index}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("vm-header", "protobuf", "host-log"):
        sub.add_parser(name).add_argument("path", type=pathlib.Path)
    isa = sub.add_parser("isa")
    isa.add_argument("catalog", type=pathlib.Path)
    isa.add_argument("semantics", type=pathlib.Path)
    cmp = sub.add_parser("compare")
    cmp.add_argument("left", type=pathlib.Path)
    cmp.add_argument("right", type=pathlib.Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "vm-header":
            result = vm_header(args.path)
        elif args.command == "protobuf":
            raw = args.path.read_bytes()
            result = {"sha256": hashlib.sha256(raw).hexdigest(), "length": len(raw),
                      "fields": protobuf_fields(raw)}
        elif args.command == "host-log":
            result = host_log_summary(args.path)
        elif args.command == "isa":
            result = isa_summary(args.catalog, args.semantics)
        else:
            result = first_difference(args.left, args.right)
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
