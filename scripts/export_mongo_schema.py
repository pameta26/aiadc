#!/usr/bin/env python3
"""
Export MongoDB collection validators and indexes from a live database and
generate an idempotent JS setup script (like mongodb/setup_database.js).

Usage:
  python scripts/export_mongo_schema.py \
    --uri mongodb://admin:password@localhost:27017/?authSource=admin \
    --db ai_agent_discovery \
    --out mongodb/setup_database.generated.js

Add --overwrite to replace mongodb/setup_database.js directly.
"""

import argparse
import json
import sys
from datetime import datetime
from typing import Dict, Any, List

from pymongo import MongoClient


def fetch_collection_infos(db) -> List[Dict[str, Any]]:
    return list(db.list_collections())


def fetch_indexes(db, name: str) -> List[Dict[str, Any]]:
    try:
        return list(db[name].list_indexes())
    except Exception:
        return []


def js_safe(value: Any) -> str:
    return json.dumps(value, default=str)


def render_create_collection(name: str, validator: Dict[str, Any]) -> str:
    if validator:
        return (
            f"db.createCollection(\"{name}\", {{\n"
            f"  validator: {js_safe(validator)}\n"
            f"}});\n"
        )
    else:
        return f"db.createCollection(\"{name}\");\n"


def render_create_index(name: str, index: Dict[str, Any]) -> str:
    # Skip the default _id_ index
    if index.get("name") == "_id_":
        return ""

    key = index.get("key", {})
    opts = {k: v for k, v in index.items() if k not in {"v", "key", "ns"}}
    # Ensure idempotency: wrap in try/catch
    return (
        "try { "
        f"db.{name}.createIndex({js_safe(key)}, {js_safe(opts)}); "
        "} catch (e) {}\n"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--uri", required=True, help="Mongo connection URI")
    parser.add_argument("--db", required=True, help="Database name")
    parser.add_argument("--out", default="mongodb/setup_database.generated.js", help="Output JS file path")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite mongodb/setup_database.js")
    args = parser.parse_args()

    client = MongoClient(args.uri)
    db = client[args.db]

    infos = fetch_collection_infos(db)

    header = (
        "// Auto-generated setup script\n"
        f"// Source DB: {args.db}\n"
        f"// Generated at: {datetime.utcnow().isoformat()}Z\n\n"
        f"db = db.getSiblingDB({js_safe(args.db)});\n\n"
    )

    body_parts: List[str] = []

    for info in infos:
        name = info.get("name")
        options = info.get("options", {})
        validator = options.get("validator") or {}
        # Ensure collection exists
        body_parts.append(
            f"if (!db.getCollectionNames().includes({js_safe(name)})) {{\n  "
            + render_create_collection(name, validator).rstrip()
            + "\n}\n"
        )
        # Ensure indexes
        for idx in fetch_indexes(db, name):
            part = render_create_index(name, idx)
            if part:
                body_parts.append(part)

    script = header + "\n".join(body_parts) + "\n"

    out_path = args.out
    if args.overwrite:
        out_path = "mongodb/setup_database.js"

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(script)

    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)

