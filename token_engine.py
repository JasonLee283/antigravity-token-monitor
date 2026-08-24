"""
Token Engine for Antigravity
Scans ~/.gemini/antigravity/conversations/ for active SQLite conversation databases,
extracts real-time LLM token statistics from Protobuf generation metadata in read-only mode.
"""

import os
import glob
import sqlite3
import time
from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple


# Default model context window sizes
MODEL_CONTEXT_LIMITS = {
    "gemini-3.7-flash": 1_048_576,
    "gemini-3.1-pro": 1_048_576,
    "gemini-2.5-flash": 1_048_576,
    "gemini-2.5-pro": 2_097_152,
    "claude-3-7-sonnet": 200_000,
    "claude-3-5-sonnet": 200_000,
    "gpt-4o": 128_000,
    "default": 1_048_576,
}


@dataclass
class TokenStats:
    conversation_id: str
    db_path: str
    last_updated: float
    model_name: str
    cached_prompt_tokens: int
    incremental_prompt_tokens: int
    output_tokens: int
    total_prompt_tokens: int
    total_tokens: int
    context_limit: int
    usage_percentage: float
    turn_count: int


class ProtobufDecoder:
    """Zero-dependency wire-type Protobuf decoder."""

    @staticmethod
    def decode_varint(data: bytes, offset: int) -> Tuple[int, int]:
        val = 0
        shift = 0
        while offset < len(data):
            b = data[offset]
            offset += 1
            val |= (b & 0x7F) << shift
            shift += 7
            if not (b & 0x80):
                break
        return val, offset

    @classmethod
    def parse_fields(cls, data: bytes) -> list:
        """Parses protobuf bytes into a list of (field_num, wire_type, value)."""
        offset = 0
        fields = []
        n = len(data)
        while offset < n:
            try:
                key, offset = cls.decode_varint(data, offset)
                field_num = key >> 3
                wire_type = key & 0x7

                if wire_type == 0:  # Varint
                    val, offset = cls.decode_varint(data, offset)
                    fields.append((field_num, wire_type, val))
                elif wire_type == 2:  # Length-delimited
                    length, offset = cls.decode_varint(data, offset)
                    if offset + length > n:
                        break
                    val_bytes = data[offset : offset + length]
                    offset += length
                    fields.append((field_num, wire_type, val_bytes))
                elif wire_type == 1:  # 64-bit
                    fields.append((field_num, wire_type, data[offset : offset + 8]))
                    offset += 8
                elif wire_type == 5:  # 32-bit
                    fields.append((field_num, wire_type, data[offset : offset + 4]))
                    offset += 4
                else:
                    break
            except Exception:
                break
        return fields


class TokenEngine:
    def __init__(self, conversations_dir: Optional[str] = None):
        if not conversations_dir:
            user_home = os.path.expanduser("~")
            self.conversations_dir = os.path.join(
                user_home, ".gemini", "antigravity", "conversations"
            )
        else:
            self.conversations_dir = conversations_dir

    def get_latest_conversation_db(self) -> Optional[str]:
        """Finds the most recently modified SQLite conversation db file."""
        if not os.path.exists(self.conversations_dir):
            return None

        pattern = os.path.join(self.conversations_dir, "*.db")
        db_files = glob.glob(pattern)
        if not db_files:
            return None

        # Sort by modification time descending
        db_files.sort(key=lambda f: os.path.getmtime(f), reverse=True)
        return db_files[0]

    def parse_token_stats(self, db_path: Optional[str] = None) -> Optional[TokenStats]:
        """Reads and extracts latest token stats from the specified or latest DB."""
        if not db_path:
            db_path = self.get_latest_conversation_db()

        if not db_path or not os.path.exists(db_path):
            return None

        conv_id = os.path.splitext(os.path.basename(db_path))[0]
        mtime = os.path.getmtime(db_path)

        # Open SQLite in URI read-only mode
        try:
            uri_path = f"file:{os.path.abspath(db_path)}?mode=ro"
            conn = sqlite3.connect(uri_path, uri=True, timeout=1.0)
            conn.execute("PRAGMA busy_timeout = 1000;")
            cursor = conn.cursor()

            # Query all metadata rows
            cursor.execute("SELECT rowid, * FROM gen_metadata ORDER BY rowid ASC;")
            rows = cursor.fetchall()
            turn_count = len(rows)
            if not rows:
                conn.close()
                return None

            # Get the latest turn's metadata
            latest_blob = rows[-1][2]  # r[2] is data blob
            conn.close()
        except Exception:
            # If database is locked or error occurs, return None gracefully
            return None

        if not latest_blob:
            return None

        # Parse Protobuf
        # Structure in gen_metadata:
        # Field 1 -> (Field 17 -> Field 2 -> inner map)
        #            Field 19: model_name string
        top_fields = ProtobufDecoder.parse_fields(latest_blob)

        cached_tokens = 0
        incremental_tokens = 0
        output_tokens = 0
        model_name = "gemini-3.7-flash"

        for fnum, wtype, val in top_fields:
            if fnum == 1 and isinstance(val, bytes):
                f1_fields = ProtobufDecoder.parse_fields(val)
                for fnum2, wtype2, val2 in f1_fields:
                    if fnum2 == 19 and isinstance(val2, bytes):
                        try:
                            model_name = val2.decode("utf-8")
                        except Exception:
                            pass
                    elif fnum2 == 17 and isinstance(val2, bytes):
                        f17_fields = ProtobufDecoder.parse_fields(val2)
                        for fnum3, wtype3, val3 in f17_fields:
                            if fnum3 == 2 and isinstance(val3, bytes):
                                inner_fields = ProtobufDecoder.parse_fields(val3)
                                inner_dict = {f: v for f, w, v in inner_fields}
                                # Field 5 = Cached prompt tokens
                                # Field 2 = Incremental/Uncached prompt tokens
                                # Field 3 or 1 = Output/Thought tokens
                                cached_tokens = inner_dict.get(5, 0)
                                incremental_tokens = inner_dict.get(2, 0)
                                output_tokens = inner_dict.get(3, inner_dict.get(1, 0))

        # Calculate totals
        total_prompt_tokens = cached_tokens + incremental_tokens
        total_tokens = total_prompt_tokens + output_tokens

        # Lookup context window limit
        context_limit = MODEL_CONTEXT_LIMITS.get(
            model_name.lower(), MODEL_CONTEXT_LIMITS["default"]
        )
        usage_percentage = (
            (total_prompt_tokens / context_limit) * 100.0 if context_limit else 0.0
        )

        return TokenStats(
            conversation_id=conv_id,
            db_path=db_path,
            last_updated=mtime,
            model_name=model_name,
            cached_prompt_tokens=cached_tokens,
            incremental_prompt_tokens=incremental_tokens,
            output_tokens=output_tokens,
            total_prompt_tokens=total_prompt_tokens,
            total_tokens=total_tokens,
            context_limit=context_limit,
            usage_percentage=round(usage_percentage, 2),
            turn_count=turn_count,
        )


if __name__ == "__main__":
    engine = TokenEngine()
    stats = engine.parse_token_stats()
    if stats:
        print("=== Antigravity Token Stats ===")
        print(f"Conversation ID : {stats.conversation_id}")
        print(f"Active Model    : {stats.model_name}")
        print(f"Turns Recorded  : {stats.turn_count}")
        print(f"Cached Input    : {stats.cached_prompt_tokens:,} tokens")
        print(f"New Input       : {stats.incremental_prompt_tokens:,} tokens")
        print(f"Output/Thinking : {stats.output_tokens:,} tokens")
        print(f"Total Context   : {stats.total_prompt_tokens:,} / {stats.context_limit:,} tokens ({stats.usage_percentage}%)")
    else:
        print("No active Antigravity conversations found.")
