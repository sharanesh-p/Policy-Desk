"""Idempotent document ingestion: validate, hash, embed outside lock, and store."""

import hashlib
import json
import re

from app import repo
from app.chunking import chunk_document
from app.db import Database
from app.domain import Invalid
from app.ports import Embedder

SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,60}$")


def parse_front_matter(raw: str) -> tuple[dict[str, str], str]:
    """Parse YAML-style key: value front matter at the top of a policy markdown file."""
    lines = raw.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        raise Invalid("Document must start with front matter.")
    meta: dict[str, str] = {}
    end_index: int | None = None
    for index, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_index = index
            break
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    if end_index is None:
        raise Invalid("Document front matter is not closed.")
    body = "\n".join(lines[end_index + 1 :]).strip()
    return meta, body


def ingest_document(
    db: Database,
    embedder: Embedder,
    tenant_id: str,
    actor_id: str,
    doc_id: str,
    title: str,
    department: str,
    body: str,
    now: float,
) -> str:
    """Return 'created', 'updated', or 'unchanged'."""
    if not SAFE_ID.match(doc_id) or not title.strip() or not SAFE_ID.match(department):
        raise Invalid("Check the document id, title and department.")
    pieces = chunk_document(body)
    if not pieces:
        raise Invalid("The document has no text.")

    digest = hashlib.sha256(
        json.dumps([title, department, body, embedder.name]).encode()
    ).hexdigest()
    with db.session() as conn:
        old = conn.execute(
            "SELECT content_hash, version FROM documents WHERE tenant_id = ? AND id = ?",
            (tenant_id, doc_id),
        ).fetchone()
    if old and old["content_hash"] == digest:
        return "unchanged"

    # Embed outside the write transaction so slow network calls never hold the DB lock.
    vectors = embedder.embed([f"{title}. {s}. {t}" for s, t in pieces], "document")
    with db.session(write=True) as conn:
        conn.execute(
            "DELETE FROM documents WHERE tenant_id = ? AND id = ?", (tenant_id, doc_id)
        )  # old chunks are removed via ON DELETE CASCADE
        conn.execute(
            "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                tenant_id,
                doc_id,
                title,
                department,
                old["version"] + 1 if old else 1,
                digest,
                now,
            ),
        )
        conn.executemany(
            "INSERT INTO chunks (tenant_id, doc_id, section, text, embedding, embed_model) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            [
                (tenant_id, doc_id, section, text, json.dumps(vector), embedder.name)
                for (section, text), vector in zip(pieces, vectors, strict=True)
            ],
        )
        repo.add_audit(conn, tenant_id, actor_id, "document_saved", doc_id, now)
    return "updated" if old else "created"
