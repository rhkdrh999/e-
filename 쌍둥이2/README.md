# Butterski/kick-fake-views

Go 기반 Kick.com 시청자 봇

## 특징
- 프록시 지원
- Docker 컨테이너화
- 동시 연결 관리
- 구조화된 로깅

## 빌드
```bash
go mod download
go build -o kick-viewbot main.go
```

## Docker 실행
```bash
docker-compose up -d
```

## 설정
- `config.json`: 설정 파일
- `proxies.txt`: 프록시 목록 (선택사항)

