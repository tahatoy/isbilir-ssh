"""Reciprocal Rank Fusion (RRF): farklı arama yöntemlerinin sıralamalarını tek sıralamada birleştirir.

Neden puanları değil sıraları birleştiriyoruz? Vektör araması 0-2 arası bir mesafe, tam metin araması
0-1000 arası bir RANK döndürür. Bu puanlar karşılaştırılamaz. RRF sadece "kaçıncı sırada" bilgisine
bakar: her listede üst sıralarda çıkan parça yüksek puan alır.

    puan(parça) = Σ ağırlık / (k + sıra)        (k = 60, literatürdeki standart değer)
"""
from __future__ import annotations

RRF_K = 60


def reciprocal_rank_fusion(ranked_lists: dict[str, list[int]], weights: dict[str, float] | None = None,
                           k: int = RRF_K) -> list[tuple[int, float, dict[str, int]]]:
    """ranked_lists: yöntem adı -> en iyiden kötüye parça Id'leri.
    Dönen: (parça Id, birleşik puan, {yöntem: sıra}) listesi, puana göre azalan."""
    weights = weights or {}
    scores: dict[int, float] = {}
    ranks: dict[int, dict[str, int]] = {}
    for method, ids in ranked_lists.items():
        w = weights.get(method, 1.0)
        for rank, chunk_id in enumerate(ids, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + w / (k + rank)
            ranks.setdefault(chunk_id, {})[method] = rank
    return sorted(((cid, score, ranks[cid]) for cid, score in scores.items()), key=lambda x: -x[1])
