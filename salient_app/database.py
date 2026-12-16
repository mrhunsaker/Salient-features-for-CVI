from __future__ import annotations
import hashlib, json, os, platform, re, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

def database_path() -> Path:
    system = platform.system()
    if system == "Windows":
        root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    elif system == "Darwin":
        root = Path.home() / "Library/Application Support"
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return root / "SalientFeatures" / "salient_features.db"

def _now(): return datetime.now(timezone.utc).isoformat()
def _slug(value): return re.sub(r"[^a-z0-9]+", "-", value.casefold()).strip("-")[:80] or "new-item"
def _connect(path=None):
    target = path or database_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(target, timeout=15)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA busy_timeout=15000")
    return db

def _fts(db):
    try:
        db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS dictionary_fts USING fts5(
            object_id UNINDEXED,label,aliases,category,feature_text,
            tokenize='unicode61 remove_diacritics 2')""")
    except sqlite3.OperationalError as exc:
        raise RuntimeError("This Python SQLite build lacks FTS5 support.") from exc

def _lower(value):
    return str(value or "").strip().lower()

def _normalize_database_text(db):
    for row in db.execute("SELECT id,label,category,description,image_brief,source_note,source_dataset,status,review_status FROM objects").fetchall():
        values = tuple((row[key] or "").lower() for key in ("label","category","description","image_brief","source_note","source_dataset","status","review_status"))
        db.execute("UPDATE objects SET label=?,category=?,description=?,image_brief=?,source_note=?,source_dataset=?,status=?,review_status=? WHERE id=?", (*values,row["id"]))
    for row in db.execute("SELECT id,label,description,review_status,source_text FROM features").fetchall():
        values = tuple((row[key] or "").lower() for key in ("label","description","review_status","source_text"))
        db.execute("UPDATE features SET label=?,description=?,review_status=?,source_text=? WHERE id=?", (*values,row["id"]))
    for row in db.execute("SELECT object_id,alias FROM aliases").fetchall():
        lowered = (row["alias"] or "").lower()
        if lowered != row["alias"]:
            db.execute("INSERT OR IGNORE INTO aliases(object_id,alias) VALUES(?,?)", (row["object_id"],lowered))
            db.execute("DELETE FROM aliases WHERE object_id=? AND alias=?", (row["object_id"],row["alias"]))

def _insert(db, entry, approved=False):
    label = _lower(entry.get("label") or entry.get("name"))
    oid = str(entry.get("id") or _slug(label)).strip()
    if not label or not oid: return
    now = _now()
    category = _lower(entry.get("category") or "uncategorized")
    description = _lower(entry.get("description"))
    image_brief = _lower(entry.get("image_brief"))
    status = _lower(entry.get("status") or ("approved" if approved else "source_dictionary_candidate"))
    review_status = "approved" if approved else _lower(entry.get("review_status") or "needs_educator_review")
    source_note = _lower(entry.get("source_note"))
    source_dataset = _lower(entry.get("source_dataset"))
    existing = db.execute("SELECT status,source_dataset FROM objects WHERE id=?", (oid,)).fetchone()
    promote_import = bool(
        approved and existing
        and existing["status"] == "source_dictionary_candidate"
        and existing["source_dataset"] in ("", source_dataset)
        and source_dataset == "user_supplied_cvi_salient_features_dictionary"
    )
    refresh_reference = bool(
        approved and existing
        and existing["status"] in ("illustrative_app_example", "source_linked_reference_example", "approved_reference_example")
    )
    if promote_import or refresh_reference:
        # Refresh approved seed records in place so existing databases receive metadata and features.
        db.execute("""UPDATE objects SET label=?,category=?,description=?,image_brief=?,status=?,
            review_status=?,is_approved=1,source_note=?,source_dataset=?,updated_at=? WHERE id=?""",
            (label,category,description,image_brief,status,review_status,source_note,source_dataset,now,oid))
        db.execute("DELETE FROM features WHERE object_id=?", (oid,))
    else:
        db.execute("""INSERT OR IGNORE INTO objects
            (id,label,category,description,image_brief,status,review_status,is_approved,source_note,source_dataset,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",
            (oid,label,category,description,image_brief,status,review_status,
             int(approved),source_note,source_dataset,now,now))
    feats = entry.get("visual_features",[]) if approved else entry.get("candidate_features",[])
    for i,f in enumerate(feats if isinstance(feats,list) else [],1):
        if not isinstance(f,dict) or not str(f.get("label") or "").strip(): continue
        visual=f.get("visual_only")
        feature_review_status = _lower(f.get("review_status") or ("approved" if approved else "unreviewed"))
        eligible = approved and visual is True and feature_review_status == "approved"
        db.execute("""INSERT OR REPLACE INTO features
            (id,object_id,label,description,visual_only,review_status,source_text,approved_for_generation)
            VALUES(?,?,?,?,?,?,?,?)""",
            (str(f.get("id") or f"{oid}-feature-{i}"),oid,_lower(f["label"]),
             _lower(f.get("description")),None if visual is None else int(bool(visual)),
             _lower(feature_review_status), _lower(f.get("source_text")), int(eligible)))
    for alias in entry.get("aliases",[]):
        if str(alias).strip(): db.execute("INSERT OR IGNORE INTO aliases VALUES(?,?)",(oid,_lower(alias)))
    if approved:
        # Remove legacy unreviewed duplicates whose label is now represented by an approved seed record.
        duplicates = db.execute(
            "SELECT id FROM objects WHERE lower(label)=? AND id<>? AND status='source_dictionary_candidate'",
            (label,oid),
        ).fetchall()
        for duplicate in duplicates:
            db.execute("DELETE FROM objects WHERE id=?", (duplicate["id"],))

def _reindex(db):
    db.execute("DELETE FROM dictionary_fts")
    rows=db.execute("""SELECT o.id,o.label,o.category,
      COALESCE((SELECT group_concat(alias,' ') FROM aliases a WHERE a.object_id=o.id),'') aliases,
      COALESCE((SELECT group_concat(label,' ') FROM features f WHERE f.object_id=o.id),'') feature_text
      FROM objects o""").fetchall()
    db.executemany("INSERT INTO dictionary_fts VALUES(?,?,?,?,?)",
      [(r["id"],r["label"],r["aliases"],r["category"],r["feature_text"]) for r in rows])

def initialize_database(seed_json: Path | None=None, path: Path | None=None):
    target=path or database_path()
    with _connect(target) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS objects(
          id TEXT PRIMARY KEY,label TEXT NOT NULL,category TEXT NOT NULL DEFAULT 'Uncategorized',
          description TEXT NOT NULL DEFAULT '',image_brief TEXT NOT NULL DEFAULT '',
          status TEXT NOT NULL DEFAULT 'candidate',review_status TEXT NOT NULL DEFAULT 'needs_educator_review',
          is_approved INTEGER NOT NULL DEFAULT 0,source_note TEXT NOT NULL DEFAULT '',
          source_dataset TEXT NOT NULL DEFAULT '',created_at TEXT NOT NULL,updated_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS features(
          id TEXT PRIMARY KEY,object_id TEXT NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
          label TEXT NOT NULL,description TEXT NOT NULL DEFAULT '',visual_only INTEGER,
          review_status TEXT NOT NULL DEFAULT 'unreviewed',source_text TEXT NOT NULL DEFAULT '',
          approved_for_generation INTEGER NOT NULL DEFAULT 0);
        CREATE INDEX IF NOT EXISTS idx_features_object ON features(object_id);
        CREATE TABLE IF NOT EXISTS aliases(object_id TEXT NOT NULL REFERENCES objects(id) ON DELETE CASCADE,
          alias TEXT NOT NULL,PRIMARY KEY(object_id,alias));
        CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);
        """)
        _fts(db)
        schema = db.execute("SELECT value FROM metadata WHERE key='schema_version'").fetchone()
        if not schema or schema[0] != "2":
            _normalize_database_text(db)
            _reindex(db)
        if seed_json and seed_json.exists():
            seed_bytes=seed_json.read_bytes()
            digest=hashlib.sha256(seed_bytes).hexdigest()
            previous=db.execute("SELECT value FROM metadata WHERE key='seed_digest'").fetchone()
            if not previous or previous[0] != digest:
                data=json.loads(seed_bytes.decode("utf-8"))
                # Idempotent inserts add newly bundled records while preserving local edits.
                for e in data.get("entries",[]): _insert(db,e,True)
                for e in data.get("candidate_entries",[]): _insert(db,e,False)
                _reindex(db)
                db.execute("INSERT OR REPLACE INTO metadata VALUES('seed_digest',?)",(digest,))
        db.execute("INSERT OR REPLACE INTO metadata VALUES('schema_version','2')")
    return target

def _item(db,oid):
    o=db.execute("SELECT * FROM objects WHERE id=?",(oid,)).fetchone()
    if not o:return None
    fs=db.execute("SELECT * FROM features WHERE object_id=? ORDER BY rowid",(oid,)).fetchall()
    aliases=db.execute("SELECT alias FROM aliases WHERE object_id=? ORDER BY alias",(oid,)).fetchall()
    return {"id":o["id"],"label":o["label"],"category":o["category"],"description":o["description"],
      "image_brief":o["image_brief"],"status":o["status"],"review_status":o["review_status"],
      "approved":bool(o["is_approved"]),"source_note":o["source_note"],"source_dataset":o["source_dataset"],
      "aliases":[a["alias"] for a in aliases],"visual_features":[{"id":f["id"],"label":f["label"],
      "description":f["description"],"visual_only":None if f["visual_only"] is None else bool(f["visual_only"]),
      "review_status":f["review_status"],"source_text":f["source_text"],
      "approved_for_generation":bool(f["approved_for_generation"])} for f in fs]}

def get_dictionary_items():
    initialize_database()
    with _connect() as db:
        ids=[r[0] for r in db.execute("SELECT id FROM objects ORDER BY label COLLATE NOCASE")]
        return [_item(db,oid) for oid in ids]

def get_approved_entries():
    entries = []
    for item in get_dictionary_items():
        if not item["approved"]:
            continue
        item["visual_features"] = [
            feature for feature in item["visual_features"]
            if feature["approved_for_generation"] and feature["visual_only"] is True
        ]
        if 2 <= len(item["visual_features"]) <= 3:
            entries.append(item)
    return entries

def get_review_queue():
    initialize_database()
    with _connect() as db:
        ids = [row[0] for row in db.execute(
            "SELECT id FROM objects WHERE is_approved=0 AND review_status!='rejected' ORDER BY created_at"
        )]
        return [_item(db, oid) for oid in ids]

def save_review_item(payload):
    if not isinstance(payload, dict):
        raise ValueError("Review submission must be an object.")
    oid = str(payload.get("item_id") or "").strip()
    action = _lower(payload.get("action") or "save")
    if action not in {"save", "approve", "reject"}:
        raise ValueError("Unknown review action.")
    label = _lower(payload.get("label"))
    category = _lower(payload.get("category"))
    description = _lower(payload.get("description"))
    source_note = _lower(payload.get("source_note"))
    if action != "reject" and not all((label, category, description, source_note)):
        raise ValueError("Complete the object name, category, description, and source fields.")
    if len(label) > 100 or len(category) > 80 or len(description) > 1200 or len(source_note) > 500:
        raise ValueError("A review field exceeds its length limit.")
    features = payload.get("features", [])
    if not isinstance(features, list) or len(features) > 20:
        raise ValueError("The review must contain no more than 20 feature records.")
    initialize_database()
    with _connect() as db:
        obj = db.execute("SELECT id,review_status,status FROM objects WHERE id=?", (oid,)).fetchone()
        if not obj:
            raise ValueError("Dictionary candidate was not found.")
        if obj["review_status"] == "rejected":
            raise ValueError("This dictionary item was rejected and is no longer in the review queue.")
        existing = {row["id"] for row in db.execute("SELECT id FROM features WHERE object_id=?", (oid,))}
        submitted = set()
        normalized = []
        for feature in features:
            if not isinstance(feature, dict):
                raise ValueError("Each feature review must be an object.")
            fid = str(feature.get("id") or "").strip()
            feature_label = _lower(feature.get("label"))
            feature_description = _lower(feature.get("description"))
            decision = _lower(feature.get("decision") or "pending")
            visual_only = feature.get("visual_only") is True
            if decision not in {"pending", "approved", "rejected"}:
                raise ValueError("Feature decisions must be pending, approved, or rejected.")
            if not feature_label or not feature_description or len(feature_label) > 120 or len(feature_description) > 600:
                raise ValueError("Every feature needs a name and a description within the field limits.")
            if fid and fid not in existing:
                raise ValueError("A submitted feature does not belong to this dictionary item.")
            if not fid:
                fid = f"{oid}-feature-{len(normalized)+1}"
                suffix = 2
                base_id = fid
                while db.execute("SELECT 1 FROM features WHERE id=?", (fid,)).fetchone():
                    fid = f"{base_id}-{suffix}"
                    suffix += 1
            if fid in submitted:
                raise ValueError("A feature was submitted more than once.")
            submitted.add(fid)
            normalized.append((fid, feature_label, feature_description, visual_only, decision))
        if action == "approve":
            if not existing.issubset(submitted):
                raise ValueError("Review every existing feature before approving the object.")
            approved = [f for f in normalized if f[4] == "approved"]
            pending = [f for f in normalized if f[4] == "pending"]
            if pending:
                raise ValueError("Resolve every feature as approved or rejected before approving the object.")
            if not 2 <= len(approved) <= 3:
                raise ValueError("Approve two or three visual features for generation.")
            if any(not f[3] for f in approved):
                raise ValueError("Every feature approved for generation must be marked visual-only.")
        now = _now()
        if action == "reject":
            db.execute("UPDATE objects SET is_approved=0,status='rejected',review_status='rejected',updated_at=? WHERE id=?", (now, oid))
            db.execute("UPDATE features SET approved_for_generation=0,review_status='rejected' WHERE object_id=?", (oid,))
        else:
            db.execute("""UPDATE objects SET label=?,category=?,description=?,source_note=?,
                is_approved=?,status=?,review_status=?,updated_at=? WHERE id=?""",
                (label, category, description, source_note, int(action == "approve"),
                 "educator_approved" if action == "approve" else (obj["status"] if obj["status"] not in {"rejected", "educator_approved"} else "candidate"),
                 "approved" if action == "approve" else "needs_educator_review", now, oid))
            for fid, feature_label, feature_description, visual_only, decision in normalized:
                approved_for_generation = int(action == "approve" and decision == "approved" and visual_only)
                db.execute("""INSERT INTO features(id,object_id,label,description,visual_only,review_status,source_text,approved_for_generation)
                    VALUES(?,?,?,?,?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET label=excluded.label,description=excluded.description,
                    visual_only=excluded.visual_only,review_status=excluded.review_status,
                    approved_for_generation=excluded.approved_for_generation""",
                    (fid, oid, feature_label, feature_description, int(visual_only), decision,
                     feature_description, approved_for_generation))
            if action == "approve":
                db.execute("UPDATE features SET approved_for_generation=0 WHERE object_id=? AND review_status!='approved'", (oid,))
        _reindex(db)
        return _item(db, oid)

def search_dictionary(query,limit=100):
    initialize_database()
    terms=re.findall(r"[\w'-]+",str(query).casefold())[:12]
    with _connect() as db:
        if terms:
            match=" AND ".join('"'+t.replace('"','""')+'"*' for t in terms)
            rows=db.execute("SELECT object_id FROM dictionary_fts WHERE dictionary_fts MATCH ? ORDER BY bm25(dictionary_fts) LIMIT ?",(match,limit)).fetchall()
            ids=[r[0] for r in rows]
        else:
            ids=[r[0] for r in db.execute("SELECT id FROM objects ORDER BY label COLLATE NOCASE LIMIT ?",(limit,))]
        return [_item(db,oid) for oid in ids]

def add_dictionary_item(payload):
    required={k:_lower(payload.get(k)) for k in ("label","category","description","source_note")}
    if not all(required.values()): raise ValueError("Complete every required field: item name, category, description, source, and features.")
    if any(len(v)>n for v,n in zip(required.values(),(100,80,1200,500))): raise ValueError("A form field exceeds its length limit.")
    features=payload.get("features")
    if not isinstance(features,list) or not 1<=len(features)<=12 or any(not str(f).strip() for f in features):
        raise ValueError("Enter between 1 and 12 nonblank candidate feature descriptions.")
    initialize_database()
    with _connect() as db:
        base=_slug(required["label"]); oid=base; i=2
        while db.execute("SELECT 1 FROM objects WHERE id=?",(oid,)).fetchone(): oid=f"{base}-{i}"; i+=1
        now=_now()
        db.execute("""INSERT INTO objects(id,label,category,description,status,review_status,is_approved,source_note,created_at,updated_at)
          VALUES(?,?,?,?,?,'needs_educator_review',0,?,?,?)""",
          (oid,required["label"],required["category"],required["description"],"user_submitted_candidate",required["source_note"],now,now))
        for i,f in enumerate(features,1):
            f=_lower(f)
            db.execute("""INSERT INTO features(id,object_id,label,description,visual_only,review_status,source_text,approved_for_generation)
              VALUES(?,?,?,?,NULL,'unreviewed',?,0)""",(f"{oid}-feature-{i}",oid,f,f,f))
        _reindex(db)
        return _item(db,oid)

def export_dictionary():
    items=get_dictionary_items(); approved=[]; candidates=[]
    for x in items:
        row={k:x[k] for k in ("id","label","category","description","status","review_status","aliases","source_note","source_dataset")}
        if x["image_brief"]:row["image_brief"]=x["image_brief"]
        key="visual_features" if x["approved"] else "candidate_features"
        row[key]=[{k:f[k] for k in ("id","label","description","visual_only","review_status","source_text")} for f in x["visual_features"]]
        (approved if x["approved"] else candidates).append(row)
    return {"schema_version":"1.1.0-sqlite","title":"Salient Features Dictionary","entries":approved,"candidate_entries":candidates}

def import_dictionary(payload):
    if not isinstance(payload,dict): raise ValueError("Import must be a JSON object.")
    approved=payload.get("entries",[]); candidates=payload.get("candidate_entries",[])
    if not isinstance(approved,list) or not isinstance(candidates,list) or len(approved)+len(candidates)>10000:
        raise ValueError("Import must contain valid entries and candidate_entries arrays.")
    initialize_database(); added=0
    with _connect() as db:
        for e,ok in [(e,True) for e in approved]+[(e,False) for e in candidates]:
            if isinstance(e,dict):
                before=db.total_changes; _insert(db,e,ok); added+=int(db.total_changes>before)
        _reindex(db)
    return {"added":added,"existing_preserved":len(approved)+len(candidates)-added}
