"""Convenience facade for commonly used BinerEx helpers."""
from .collections import chunk, compact, deep_merge, first, flatten, frequencies, group_by, last, omit, partition, pick, pluck, unique
from .filesystem import atomic_write_text, ensure_dir, file_size, find_files, human_size, read_json, safe_filename, safe_join, sha256_file, write_json
from .text import camel_case, contains_any, is_palindrome, kebab_case, mask, normalize_whitespace, pascal_case, remove_accents, reverse_words, slugify, snake_case, truncate, word_count, words

__all__ = [
    "chunk", "compact", "deep_merge", "first", "flatten", "frequencies",
    "group_by", "last", "omit", "partition", "pick", "pluck", "unique",
    "atomic_write_text", "ensure_dir", "file_size", "find_files", "human_size",
    "read_json", "safe_filename", "safe_join", "sha256_file", "write_json",
    "camel_case", "contains_any", "is_palindrome", "kebab_case", "mask",
    "normalize_whitespace", "pascal_case", "remove_accents", "reverse_words",
    "slugify", "snake_case", "truncate", "word_count", "words",
]
