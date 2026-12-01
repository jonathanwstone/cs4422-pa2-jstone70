import sys
sys.path.insert(0, "src")
from evaluate import (precision_at_10, judged_at_10, reciprocal_rank,
                      average_precision, ndcg_at_10, dcg)

ranking = ["d1", "d2", "d3", "d4", "d5"]
rels = {"d1": 2, "d2": 0, "d3": 1, "d6": 1, "d7": 0}

print(precision_at_10(ranking, rels))                   # 0.2
print(judged_at_10(ranking, rels))                      # 0.3
print(judged_at_10(["d7", "d2"], rels))                 # 0.2
print(reciprocal_rank(ranking, rels))                   # 1.0
print(reciprocal_rank(["d2", "d4", "d3"], rels))        # 0.3333...
print(average_precision(ranking, rels))                 # about 0.5556
print(ndcg_at_10(ranking, rels))                        # about 0.8473
print(dcg([2, 0, 1]))                                   # 3.5
print(dcg([2, 1, 1, 0, 0]))                             # about 4.1309