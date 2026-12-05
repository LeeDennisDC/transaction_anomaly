# 실행 결과

자동 생성된 실행 수치입니다. 평균 ± 시드 간 표준편차(ddof=0)를 표시합니다.
신뢰구간이나 유의성 검정 결과가 아닙니다.

| 방법 | 지표 | 평균 | 표준편차 | 반복 수 |
| --- | --- | ---: | ---: | ---: |
| max_zscore | average_precision | 0.779966 | 0.020946 | 3 |
| max_zscore | roc_auc | 0.967388 | 0.004124 | 3 |
| max_zscore | precision | 0.438063 | 0.040053 | 3 |
| max_zscore | recall | 0.826667 | 0.012472 | 3 |
| max_zscore | false_positive_rate | 0.056491 | 0.007986 | 3 |
| max_zscore | threshold | 2.432055 | 0.063922 | 3 |
| isolation_forest | average_precision | 0.388068 | 0.028201 | 3 |
| isolation_forest | roc_auc | 0.937282 | 0.003927 | 3 |
| isolation_forest | precision | 0.343194 | 0.024777 | 3 |
| isolation_forest | recall | 0.540000 | 0.037417 | 3 |
| isolation_forest | false_positive_rate | 0.054561 | 0.004473 | 3 |
| isolation_forest | threshold | 0.558851 | 0.004753 | 3 |

## 설정

```json
{
  "dataset": "synthetic; not actual financial transactions",
  "seeds": [
    11,
    22,
    33
  ],
  "train_normal": 2000,
  "validation_normal": 1000,
  "test_normal": 1900,
  "test_anomalous": 100,
  "validation_fpr_target": 0.05
}
```

실험 방법과 한계는 [README](../README.md)를 확인하세요.
