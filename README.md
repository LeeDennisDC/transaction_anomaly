# 합성 거래 이상 탐지: 통계 기준선과 Isolation Forest

Python으로 재현 가능한 소규모 AI 비교 실험입니다. 코드·문서는 AI 보조로 작성했고, 기본 실행 결과를 함께 제공합니다. 별도의 API 키, GPU, 유료 서비스는 필요 없습니다.

## 연구 질문

정상 거래만 학습할 때 복잡한 이상 탐지 모델이 단순한 통계 기준선보다 항상 좋은가?

z-score 기준선은 표준화한 특성 중 가장 극단적인 값을 점수로 사용합니다. Isolation Forest는 무작위 분할로 쉽게 고립되는 관측값에 높은 이상 점수를 부여합니다. 코드에서 `score_samples`의 부호를 바꿔 두 방식 모두 큰 값이 더 이상하도록 맞췄습니다.

## 데이터

실제 금융 기록이 아닌 합성 데이터입니다. 로그 금액, 활동량, 거리, 기기 위험도에 대응하는 추상적인 4개 특성을 생성합니다. 정상 특성 사이에 상관관계를 넣고, 이상 표본은 일부 축을 이동시켜 만듭니다. 개인정보나 실제 거래 데이터는 사용하지 않습니다.

## 실행 방법

Python 3.10 또는 3.11을 권장합니다. 실제 검증 환경은 Python 3.10.11 / Windows입니다.
터미널에서 **이 README가 있는 프로젝트 폴더로 이동한 뒤** 실행합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

macOS/Linux:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
```

패키지 설치에만 인터넷이 필요합니다. 설치 후 데이터 생성·학습·평가는 오프라인으로 실행됩니다.
상위 묶음 폴더의 가상환경을 사용한다면 설치를 반복하지 않고 `..\.venv\Scripts\python.exe main.py`로 실행할 수 있습니다.

가상환경의 Python을 사용해 실험 조건을 바꾸는 예시:

```bash
python main.py --seeds 41 42 43 --output results_new_seeds
```

위 `python`은 활성화한 가상환경의 명령을 뜻합니다. 활성화하지 않았다면 앞의 명시적인 가상환경 Python 경로로 바꾸세요.
`--help`로 지원 인수를 확인할 수 있습니다. 기본 출력은 프로젝트 안의 `results/`이고, 같은 출력 경로로 재실행하면 같은 이름의 결과를 덮어씁니다.

## 실험 설계

1. 시드별로 정상 학습 2,000개, 정상 검증 1,000개, 테스트 정상 1,900개 + 이상 100개를 독립 생성합니다.
2. 학습 데이터로만 표준화를 맞춥니다.
3. 최대 절대 z-score와 Isolation Forest(나무 150개)를 비교합니다.
4. 두 방법 모두 검증 정상 점수의 95% 분위수를 탐지 임곗값으로 정합니다.
5. 테스트의 이상 여부는 최종 평가에만 사용합니다. 검증에서 목표로 한 오탐률 5%가 테스트에서 정확히 재현되지는 않습니다.

## 평가 지표

- Average Precision(AP): 정밀도-재현율 관계를 요약하는 순위 지표. 클수록 좋으며, 이 테스트의 양성 비율은 5%입니다.
- ROC AUC: 전체 임곗값에서의 구분 능력.
- Precision, Recall, False positive rate: 검증으로 정한 임곗값에서의 탐지 특성.

## 기본 결과와 해석

기본 실행의 AP는 최대 z-score가 약 0.780, Isolation Forest가 약 0.388이었습니다. 이 데이터는 특정 축을 이동시켜 이상을 만들었으므로 단순 극단값 탐지에 유리합니다. 복잡한 모델이 항상 우수하지 않으며, 생성 방식과 데이터 특성을 함께 해석해야 합니다.

수치 원본은 [metrics.csv](results/metrics.csv), 평균·표준편차는 [REPORT.md](results/REPORT.md)를 확인하세요.
[summary.json](results/summary.json)에 설정과 주요 패키지 버전이 저장됩니다.
표준편차는 실행 시드의 모집단 표준편차(ddof=0)이며 통계적 유의성이나 신뢰구간을 뜻하지 않습니다.

![모델 비교](results/comparison.png)

## 생성 파일

- `results/metrics.csv`: 시드·방법별 수치
- `results/summary.json`: 실행 설정, 버전, 평균·표준편차
- `results/REPORT.md`: 결과 표
- `results/comparison.png`: 핵심 지표 비교
- `results/precision_recall.png`: 첫 번째 시드의 정밀도-재현율 곡선

## 한계

실제 사기 탐지 성능을 보여주는 결과가 아닙니다. 정상만 있는 학습·검증 데이터와 고정된 이상 비율은 현실을 단순화한 가정입니다. AP는 이상 비율의 영향을 받습니다. 분포 변화, 시간 순서, 비용 민감도는 다루지 않습니다.

## 직접 확장해 볼 실험

- 단일 축 극단값 대신 정상 상관관계를 깨뜨리는 이상을 생성해 보세요.
- 검증 분위수를 90%, 99%로 바꾸고 오탐률과 재현율의 변화를 비교해 보세요.

## 코드 구조와 제출 기록

- `main.py`: 데이터 준비, 학습, 평가, 시각화
- `experiment_utils.py`: 수치 저장과 공통 그래프
- `requirements.txt`: 직접 의존성 버전
- `.gitignore`: 가상환경과 Python 캐시 제외

각 폴더를 별도 GitHub 저장소로 올릴 수 있으며 다른 프로젝트의 코드에 의존하지 않습니다.
본인이 바꾼 조건, 실행 결과, 해석은 [EXPERIMENT_NOTES.md](EXPERIMENT_NOTES.md)에 별도로 기록하세요.
