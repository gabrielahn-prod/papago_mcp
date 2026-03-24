# Papago MCP Server

Python과 `fastmcp`로 만든 Papago 번역 MCP 서버입니다.

## 기능

- `translate_text`: source, target, text를 받아 Papago 번역 실행
- `detect_and_translate`: target, text만 받아 `auto` source로 번역 실행

## 환경변수

`.env` 파일을 만들고 아래 값을 넣습니다.

```env
clinetID=your_naver_client_id
clientSecret=your_naver_client_secret
```

서버는 기본적으로 위 두 키를 사용합니다. 추가로 `clientID`, `PAPAGO_CLIENT_ID`, `CLIENT_SECRET`, `PAPAGO_CLIENT_SECRET`도 호환됩니다.

## 실행

```bash
cp .env.example .env
docker compose up --build
```

기본 포트는 `8001`입니다.

## 로컬 실행

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.main
```
