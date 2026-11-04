"""Kısayol: repo kökünden değerlendirmeyi çalıştırır.

    src/ai-service/.venv/Scripts/python eval/run_eval.py --split test --rerank

Asıl kod src/ai-service/evaluation/run_retrieval_eval.py içindedir; bu dosya yalnızca
import yolunu ayarlayıp onu çağırır.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "ai-service"))

from evaluation.run_retrieval_eval import main  # noqa: E402

if __name__ == "__main__":
    main()
