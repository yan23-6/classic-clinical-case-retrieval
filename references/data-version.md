# 数据版本

运行时版本与输入哈希见 `../data/build-manifest.json`。索引必须能从确认后的B01—B08规范JSONL完全重建。

纠错顺序：原页复核记录或规范JSONL → 重建SQLite → 重新运行检索验收。禁止直接修改SQLite来掩盖上游错误。
