# 执行 Seed：在 backend 目录下运行
# 用法: python run_seed.py  或  python -m app.seed
# 修订: v1 | jiajing(jiajing@163.com)

import sys
from pathlib import Path

# 保证 backend 在 path 中（支持从项目根或 backend 运行）
_backend = Path(__file__).resolve().parent
if str(_backend) not in sys.path:
    sys.path.insert(0, str(_backend))

from app.seed import run_seed

if __name__ == "__main__":
    run_seed()
