![Check My Totals. 검은 고양이가 접힌 주문표에서 빨간 줄 하나를 끌어낸다.](docs/assets/cover-small.png)

# Check My Totals

[English](README.md) · [바로 시작하기](START.md) · [주문표 예제](docs/practice.md) · [검사 도구](docs/tools.md) · [작업 기록 양식](templates/work-notes.md)

[Claude에서 표 검토하기](plugins/check-my-totals/README.md) · [Codex에서 로컬 파일 검사하기](codex-plugins/check-my-totals/README.md)

주문표에서 세 행을 지웠는데 합계는 한 건 값만큼 줄었다. 나머지 두 행은 어디로 갔을까?

![주문표에서 세 행이 빠져도 합계는 한 건만큼 줄어든다.](docs/assets/demo.gif)

[원본](practice/raw.csv)과 [수정본](practice/candidate.csv)을 비교하면 이유가 보인다.

| 빠진 행 | 원본의 금액 | 합계에 미친 영향 |
| :--- | ---: | ---: |
| A02가 두 번째로 나온 행 | 200.20 | −200.20 |
| A03 | 빈칸 | 집계에서 제외 |
| A05 | oops | 집계에서 제외 |

원본에서 숫자로 읽힌 금액만 더하면 475.50이다. 수정본은 275.30이다. 빈칸과 문자열은 처음부터 합계에 들어가지 않았다. 두 행의 실제 금액은 알 수 없다.

그럼 A02는 지워도 됐을까? 같은 가격의 상품 두 개를 한꺼번에 주문했을 수도 있다. 주문 한 건이 여러 행에 걸칠 수 있다면 상세 항목 번호를 대조한 뒤 정리해야 한다.

Claude에서는 두 표를 대화창에 붙여 넣고 합계가 달라진 이유를 묻는다. Codex에서는 컴퓨터에 있는 CSV나 TSV 파일을 직접 비교하고, 제출할 폴더에 빠진 파일이 있는지도 확인할 수 있다.

[플러그인 설치 방법](README.md#install-a-plugin)

## 과제에 쓸 도구를 함께 가져오려면

저장소 전체에는 데이터 분석부터 앱 구현, 제출 파일 점검까지 필요한 작업을 골라 쓸 수 있도록 스킬 다섯 개와 검사 도구 두 개가 들어 있다.

먼저 과제에서 AI 사용과 공개 저장소 접근을 허용하는지 확인한다. 허용된 환경에서는 아래 내용을 작업 중인 Codex에 한 번 전달하면 된다.

```text
현재 과제의 작업 폴더와 기존 지침을 먼저 확인해 주세요.
https://github.com/Love-Ash/check-my-totals.git 를
그 과제 폴더의 .prep/check-my-totals에 clone해 주세요.
대상 폴더가 이미 있으면 덮어쓰거나 삭제하지 말고 다른 빈 경로를 쓰세요.
가져온 저장소의 START.md를 읽고 실제 과제에 맞는 스킬을 적용해 진행해 주세요.
```

<details>
<summary>터미널에서 직접 가져오기</summary>

과제 폴더에서 실행한다. 이미 같은 경로가 있다면 다른 빈 경로를 선택한다.

```sh
git clone https://github.com/Love-Ash/check-my-totals.git .prep/check-my-totals
git -C .prep/check-my-totals rev-parse HEAD
```

커밋을 확인한 다음 [시작 요청문](docs/start.md#첫-요청문)을 전달한다. 작업 위치는 과제 폴더에 둔다. 상위 폴더에서 스킬이 자동으로 보이지 않으면 [경로를 직접 지정하는 방법](docs/start.md#스킬-호출과-인식-확인)을 따른다. 전역 설정은 바꾸지 않는다.

공개 GitHub 접근이 막혀 있다면 해당 환경의 안내를 따른다. 개인 계정이나 개인 파일 업로드로 우회하지 않는다.

</details>

## 어디부터 볼까?

| 지금 확인하려는 것 | 열어볼 곳 |
| :--- | :--- |
| 어떤 결정을 직접 내리고 어디까지 맡길까? | [목표와 작업 범위](.agents/skills/task-steering/SKILL.md) |
| 합계가 달라진 이유가 뭘까? | [표 분석](.agents/skills/tabular-analysis/SKILL.md) / [표 검사기](tools/tablecheck.py) |
| 사용자가 앱에서 끝까지 해야 하는 일은 뭘까? | [앱 구현](.agents/skills/app-delivery/SKILL.md) |
| 빠진 파일이나 잘못된 필드가 있을까? | [제출 전 확인](.agents/skills/artifact-checking/SKILL.md) / [파일 검사기](tools/artifactcheck.py) |
| 결과가 나온 과정과 한계를 어떻게 설명할까? | [결과 설명](.agents/skills/explain-artifact/SKILL.md) |

## 예제로 확인하기

스킬은 Markdown으로 읽을 수 있다. 검사기를 쓰려면 Python 3.10 이상이 필요하다. 저장소 루트에서 실행하면 위 예제의 집계 전후를 볼 수 있다.

```sh
python tools/tablecheck.py inspect practice/raw.csv --key order_id --numeric amount
python tools/tablecheck.py compare practice/raw.csv practice/candidate.csv --key order_id --numeric amount --group region
```

먼저 중복 주문 번호, 금액이 비어 있는 행, 숫자로 읽히지 않는 행이 각각 하나씩 잡히는지 확인한다. 그 다음 합계 차이가 −200.20인지 대조한다. [연습 안내](docs/practice.md)를 따라가면 결과를 요약하고 제출 형식까지 검사할 수 있다. Python을 쓸 수 없는 환경에서는 문서와 제공된 프로젝트 도구로 확인한다.

<details>
<summary>사용 범위와 검사 한계</summary>

[Cofa의 공개 설명](https://www.getcofa.com/ko)은 결과물의 기술적 품질, AI 작업을 조정하는 의도, 실제 결과를 이해하는 인지를 구분한다. 이 묶음은 실행 검사, 목표와 범위 설정, 산출물 설명을 연결하도록 구성했다. 개별 시험의 배점과 성과를 보장하지 않는다.

검사기는 명시한 조건만 확인한다. 정상 사례뿐 아니라 알려진 오류를 넣어 검사가 반응하는지 확인하고 중요한 계산을 별도로 대조한다. 자동 수집되는 실행 흔적을 꾸며 내지 않고, 선택 이유와 미확인 한계만 필요한 만큼 보완한다.

이 묶음은 네트워크, 외부 모델 연결과 자동 화면 조작을 사용하지 않는다. 예제 데이터는 합성이며 완성된 시험 답안이 아니다. 적용 규정에서 AI를 금지하는 답변 단계에서는 사용하지 않는다.

[전처리 후보 검토](practice/brief.md)에서 어떤 근거로 행을 남기거나 제외할지 연습할 수 있다. 다음 명령은 도구의 테스트를 실행한다.

```sh
python -m unittest discover -s tests -v
```

사용한 커밋을 기록하고 해당 환경의 공개 유지 조건을 따른다. 개인 경로, 인증 정보, 실제 과제 데이터와 보고서는 공개 저장소에 올리지 않는다. 작업용 파일은 별도 폴더에 둔다.

</details>

[MIT 라이선스](LICENSE)
