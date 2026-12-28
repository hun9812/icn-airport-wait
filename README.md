# 인천공항 출국장 대기시간 수집기

인천공항 제1여객터미널 출국장의 대기시간과 대기 인원을 2분마다 받아 원본 그대로 저장합니다.
[공공데이터포털 API](https://www.data.go.kr/data/15148225/openapi.do)는 현재 값만 제공하므로, 시간대별 변화를 보려면 직접 쌓아 두어야 합니다.

## 동작

1. systemd 타이머가 2분마다 `airport_wait.main`을 한 번 실행합니다.
2. API를 호출하고 응답을 검사합니다. 상태 코드가 200이 아니거나, 200이어도 본문의 결과 코드가 `00`이 아니면 예외를 내고 저장하지 않습니다.
3. 정상 응답은 가공하지 않고 `data/raw/t1/날짜/시각.json`에 저장합니다. 날짜와 시각은 UTC 기준입니다.

2분 간격은 하루 720회 호출이라 개발계정 한도(1,000회) 안에 들어옵니다.

응답에는 출국장마다 이런 값이 들어 있습니다.

```json
{"gateId": "DG3_E", "terminalId": "P01", "waitTime": "43", "waitLength": "186", "occurtime": "20261222115800"}
```

`DG3_E`는 3번 출국장 동편, `waitTime`은 대기시간(분), `waitLength`는 대기 인원입니다.

## 실행

Python 3.12 이상과 [uv](https://docs.astral.sh/uv/)가 필요합니다.

```bash
git clone https://github.com/hun9812/icn-airport-wait.git
cd icn-airport-wait
uv sync
```

공공데이터포털에서 받은 키 중 **디코딩(Decoding) 키**를 `.env` 파일에 넣습니다.
인코딩 키를 넣으면 요청할 때 한 번 더 인코딩되어 인증에 실패합니다.

```text
DATA_GO_KR_KEY=디코딩_키
```

```bash
uv run --env-file .env python -m airport_wait.main
```

성공하면 `저장 완료`가 출력되고 파일이 하나 생깁니다.

## 2분마다 자동 실행

`deploy/`에 systemd 사용자 유닛이 있습니다. 경로가 `~/ICN_congestion_projects` 기준이므로, 다른 폴더에 받았다면 `airport-wait.service`의 경로를 먼저 고칩니다.

```bash
mkdir -p ~/.config/systemd/user
cp deploy/airport-wait.* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now airport-wait.timer
```

로그아웃한 뒤에도 계속 실행하려면 `loginctl enable-linger`를 한 번 실행합니다.
실행 기록은 `journalctl --user -u airport-wait`로 봅니다.

## 테스트

```bash
uv run pytest
```

API 키와 네트워크 없이 실행됩니다. 정상 응답, 403 응답, 상태 코드는 200이지만 내용이 오류인 응답, 수집에 실패하면 저장하지 않는 동작, 파일 저장 경로를 확인합니다.

## 코드

| 파일 | 역할 |
| --- | --- |
| `main.py` | 환경 변수에서 키를 읽고 구성 요소를 조립해 한 번 실행 |
| `collector.py` | 받기, 수집 시각 기록, 저장의 순서만 담당 |
| `incheon_api.py` | API 호출과 오류 판별 |
| `local_store.py` | 날짜별 폴더에 원본 저장 |

위 파일은 `src/airport_wait/` 아래에 있습니다.
`Collector`는 데이터 출처, 저장소, 시계를 밖에서 받습니다. 테스트에서는 가짜로 바꿔 끼우고, 나중에 저장소를 DB로 바꿔도 수집 코드는 그대로 둘 수 있습니다.

## 현재 범위

- 제1여객터미널만 수집합니다.
- 실패한 회차는 다시 시도하지 않으므로 그 시각의 데이터가 비게 됩니다.
- 저장한 데이터를 조회하는 기능은 아직 없습니다.
