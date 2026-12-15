# db.py
"""
db.py — دیتابیس فایل JSON با API شبه-SQL (قالب قدیمی)

ویژگی‌ها:
  • ذخیره‌سازی JSON
  • قالب قدیمی XOR + Base64 برای پنهان‌سازی؛ رمزنگاری امن نیست و برای داده حساس مناسب نیست
  • API شبه-SQL:
      db.insert("users", {"name": "علی", "age": 30})
      db.select("users", where="age > 18", order_by="age", desc=True, limit=5)
      db.update("users", {"age": 31}, where="name = 'علی'")
      db.delete("users", where="age < 18")
  • پشتیبانی از عملگرهای =, !=, >, <, >=, <=, LIKE, IN
  • تراکنش (commit / rollback)
  • ایندکس ساده برای جستجوی سریع
  • جدول‌ها با auto-id
  • پشتیبان‌گیری خودکار
  • نخ‌امن (thread-safe)
"""

import json
import os
import base64
import hashlib
import threading
import shutil
from datetime import datetime
from pathlib import Path


# ============================================================
#  قالب قدیمی obfuscation (XOR با کلید مشتق‌شده؛ رمزنگاری امن نیست)
# ============================================================

def _derive_key(password: str) -> bytes:
    return hashlib.sha256(password.encode("utf-8")).digest()


def _xor_bytes(data: bytes, key: bytes) -> bytes:
    return bytes(b ^ key[i % len(key)] for i, b in enumerate(data))


def _encrypt(text: str, password: str) -> str:
    key = _derive_key(password)
    raw = text.encode("utf-8")
    return base64.b64encode(_xor_bytes(raw, key)).decode("ascii")


def _decrypt(token: str, password: str) -> str:
    key = _derive_key(password)
    raw = base64.b64decode(token.encode("ascii"))
    return _xor_bytes(raw, key).decode("utf-8")


# ============================================================
#  خطاها
# ============================================================

class DBError(Exception):
    pass


class TableNotFound(DBError):
    pass


class InvalidQuery(DBError):
    pass


# ============================================================
#  پارسر WHERE
# ============================================================

_OPERATORS = ("!=", ">=", "<=", "=", ">", "<", "LIKE", "IN")

def _parse_condition(cond: str):
    """یک شرط مثل 'age > 18' را به (field, op, value) تجزیه می‌کند."""
    cond = cond.strip()
    for op in ("!=", ">=", "<=", "LIKE", "IN", "=", ">", "<"):
        idx = cond.upper().find(f" {op} ")
        if idx != -1:
            field = cond[:idx].strip()
            value = cond[idx + len(op) + 2:].strip()
            return field, op, value
    raise InvalidQuery(f"شرط نامعتبر: {cond!r}")


def _coerce(value: str):
    """رشته مقدار را به نوع مناسب تبدیل می‌کند."""
    v = value.strip()
    if (v.startswith("'") and v.endswith("'")) or (v.startswith('"') and v.endswith('"')):
        return v[1:-1]
    if v.lower() == "true":
        return True
    if v.lower() == "false":
        return False
    if v.lower() == "null" or v.lower() == "none":
        return None
    try:
        return int(v)
    except ValueError:
        pass
    try:
        return float(v)
    except ValueError:
        pass
    return v


def _match(row: dict, field: str, op: str, raw_value: str) -> bool:
    if field not in row:
        return False
    actual = row[field]

    if op == "IN":
        # value مثل: (1, 2, 3)
        v = raw_value.strip()
        if v.startswith("(") and v.endswith(")"):
            items = [_coerce(x) for x in v[1:-1].split(",")]
        else:
            items = [_coerce(x) for x in v.split(",")]
        return actual in items

    expected = _coerce(raw_value)

    if op == "=":
        return actual == expected
    if op == "!=":
        return actual != expected
    if op == ">":
        return actual > expected
    if op == "<":
        return actual < expected
    if op == ">=":
        return actual >= expected
    if op == "<=":
        return actual <= expected
    if op == "LIKE":
        # % = هر تعداد کاراکتر، _ = یک کاراکتر
        import re
        pattern = re.escape(str(expected)).replace(r"\%", ".*").replace(r"\_", ".")
        return re.fullmatch(pattern, str(actual), re.IGNORECASE) is not None
    raise InvalidQuery(f"عملگر نامعتبر: {op}")


def _match_where(row: dict, where: str | None) -> bool:
    if not where:
        return True
    # پشتیبانی از AND / OR ساده (بدون پرانتز)
    for or_part in where.split(" OR "):
        and_parts = or_part.split(" AND ")
        if all(_match(row, *_parse_condition(c)) for c in and_parts):
            return True
    return False


# ============================================================
#  دیتابیس
# ============================================================

class Database:
    def __init__(self, path="data.db", password="secret", auto_backup=True):
        self.path = Path(path)
        self.password = password
        self.auto_backup = auto_backup
        self._lock = threading.RLock()

        self._data = {}          # {table: [rows]}
        self._next_id = {}       # {table: int}
        self._indexes = {}       # {table: {field: {value: [row_ids]}}}
        self._snapshot = None    # برای rollback
        self._in_transaction = False

        self._load()

    # ---------- ذخیره/بارگذاری ----------

    def _load(self):
        if self.path.exists():
            try:
                raw = self.path.read_text(encoding="utf-8")
                decrypted = _decrypt(raw, self.password)
                payload = json.loads(decrypted)
                self._data = payload.get("data", {})
                self._next_id = payload.get("next_id", {})
            except Exception as e:
                raise DBError(f"خطا در بارگذاری دیتابیس: {e}")
        else:
            self._data = {}
            self._next_id = {}

    def _save(self):
        if self.auto_backup and self.path.exists():
            backup = self.path.with_suffix(self.path.suffix + ".bak")
            shutil.copy2(self.path, backup)

        payload = {
            "version": 1,
            "data": self._data,
            "next_id": self._next_id,
            "updated_at": datetime.now().isoformat(),
        }
        raw = json.dumps(payload, ensure_ascii=False, indent=2)
        encrypted = _encrypt(raw, self.password)
        self.path.write_text(encrypted, encoding="utf-8")

    # ---------- تراکنش ----------

    def begin(self):
        with self._lock:
            if self._in_transaction:
                raise DBError("تراکنش قبلاً شروع شده")
            self._snapshot = json.loads(json.dumps(self._data))
            self._snapshot_next = dict(self._next_id)
            self._in_transaction = True
        return self

    def commit(self):
        with self._lock:
            if not self._in_transaction:
                raise DBError("تراکنشی فعال نیست")
            self._in_transaction = False
            self._snapshot = None
            self._save()

    def rollback(self):
        with self._lock:
            if not self._in_transaction:
                raise DBError("تراکنشی فعال نیست")
            self._data = self._snapshot
            self._next_id = self._snapshot_next
            self._in_transaction = False
            self._snapshot = None
            self._rebuild_indexes()

    def __enter__(self):
        return self.begin()

    def __exit__(self, exc_type, exc, tb):
        if exc_type is None:
            self.commit()
        else:
            self.rollback()
        return False

    # ---------- جدول ----------

    def _ensure_table(self, table: str):
        if table not in self._data:
            self._data[table] = []
            self._next_id[table] = 1

    def tables(self):
        return list(self._data.keys())

    def drop(self, table: str):
        with self._lock:
            if table not in self._data:
                raise TableNotFound(table)
            del self._data[table]
            del self._next_id[table]
            self._indexes.pop(table, None)
            if not self._in_transaction:
                self._save()

    def count(self, table: str, where: str | None = None) -> int:
        with self._lock:
            self._ensure_table(table)
            return sum(1 for r in self._data[table] if _match_where(r, where))

    # ---------- INSERT ----------

    def insert(self, table: str, record: dict, auto_commit=True) -> dict:
        with self._lock:
            self._ensure_table(table)
            if "_id" in record:
                raise DBError("فیلد _id خودکار است؛ وارد نکن")
            new = {"_id": self._next_id[table], **record}
            self._data[table].append(new)
            self._next_id[table] += 1
            if auto_commit and not self._in_transaction:
                self._save()
            return new

    def insert_many(self, table: str, records: list[dict], auto_commit=True):
        with self._lock:
            results = [self.insert(table, r, auto_commit=False) for r in records]
            if auto_commit and not self._in_transaction:
                self._save()
            return results

    # ---------- SELECT ----------

    def select(self, table: str, where=None, order_by=None,
               desc=False, limit=None, offset=0, fields=None):
        with self._lock:
            self._ensure_table(table)
            rows = [r for r in self._data[table] if _match_where(r, where)]

            if order_by:
                try:
                    rows = sorted(
                        rows,
                        key=lambda r: (r.get(order_by) is None, r.get(order_by)),
                        reverse=desc,
                    )
                except TypeError:
                    rows = sorted(
                        rows,
                        key=lambda r: str(r.get(order_by)),
                        reverse=desc,
                    )

            if offset:
                rows = rows[offset:]
            if limit is not None:
                rows = rows[:limit]

            if fields:
                wanted = [f.strip() for f in fields.split(",")]
                rows = [{k: r.get(k) for k in wanted} for r in rows]

            return [dict(r) for r in rows]

    def find(self, table: str, **kwargs) -> list[dict]:
        """جستجوی ساده با فیلد=مقدار."""
        with self._lock:
            self._ensure_table(table)
            return [
                dict(r) for r in self._data[table]
                if all(r.get(k) == v for k, v in kwargs.items())
            ]

    def find_one(self, table: str, **kwargs):
        rows = self.find(table, **kwargs)
        return rows[0] if rows else None

    def get(self, table: str, id: int):
        with self._lock:
            self._ensure_table(table)
            for r in self._data[table]:
                if r["_id"] == id:
                    return dict(r)
            return None

    # ---------- UPDATE ----------

    def update(self, table: str, changes: dict, where: str | None = None,
               auto_commit=True) -> int:
        with self._lock:
            self._ensure_table(table)
            changed = 0
            for r in self._data[table]:
                if _match_where(r, where):
                    for k, v in changes.items():
                        if k == "_id":
                            continue
                        r[k] = v
                    changed += 1
            if auto_commit and not self._in_transaction:
                self._save()
            return changed

    def update_by_id(self, table: str, id: int, changes: dict, auto_commit=True):
        return self.update(table, changes, where=f"_id = {id}", auto_commit=auto_commit)

    # ---------- DELETE ----------

    def delete(self, table: str, where: str | None = None,
               auto_commit=True) -> int:
        with self._lock:
            self._ensure_table(table)
            if where is None:
                removed = len(self._data[table])
                self._data[table] = []
            else:
                before = len(self._data[table])
                self._data[table] = [
                    r for r in self._data[table] if not _match_where(r, where)
                ]
                removed = before - len(self._data[table])
            if auto_commit and not self._in_transaction:
                self._save()
            return removed

    def delete_by_id(self, table: str, id: int, auto_commit=True):
        return self.delete(table, where=f"_id = {id}", auto_commit=auto_commit)

    # ---------- ایندکس ----------

    def create_index(self, table: str, field: str):
        with self._lock:
            self._ensure_table(table)
            idx = {}
            for r in self._data[table]:
                val = r.get(field)
                if val is not None:
                    idx.setdefault(val, []).append(r["_id"])
            self._indexes.setdefault(table, {})[field] = idx
        return self

    def _rebuild_indexes(self):
        for table, fields in list(self._indexes.items()):
            for field in list(fields.keys()):
                self.create_index(table, field)

    def lookup(self, table: str, field: str, value) -> list[dict]:
        """جستجوی سریع با ایندکس."""
        with self._lock:
            idx = self._indexes.get(table, {}).get(field)
            if idx is None:
                return self.find(table, **{field: value})
            ids = set(idx.get(value, []))
            return [dict(r) for r in self._data[table] if r["_id"] in ids]

    # ---------- ابزار ----------

    def stats(self) -> dict:
        with self._lock:
            return {
                "tables": {
                    t: {
                        "rows": len(rows),
                        "next_id": self._next_id.get(t, 1),
                    }
                    for t, rows in self._data.items()
                },
                "file": str(self.path),
                "size_kb": round(self.path.stat().st_size / 1024, 2)
                if self.path.exists() else 0,
            }

    def to_json(self, table: str, where: str | None = None) -> str:
        return json.dumps(self.select(table, where=where),
                          ensure_ascii=False, indent=2)

    def change_password(self, new_password: str):
        with self._lock:
            self.password = new_password
            if not self._in_transaction:
                self._save()

    def close(self):
        with self._lock:
            if not self._in_transaction:
                self._save()