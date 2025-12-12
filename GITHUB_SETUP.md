# GitHub 저장소 설정 가이드

## 1단계: GitHub에서 새 저장소 생성

1. https://github.com 에 로그인
2. 우측 상단의 "+" 버튼 클릭 → "New repository" 선택
3. 저장소 이름 입력 (예: `my-project-backup`)
4. Public 또는 Private 선택
5. **"Initialize this repository with a README" 체크하지 않기** (이미 로컬에 파일이 있으므로)
6. "Create repository" 클릭

## 2단계: 원격 저장소 연결 및 푸시

GitHub에서 저장소를 생성하면 URL이 표시됩니다. 예:
- `https://github.com/사용자명/저장소명.git`

다음 명령어를 실행하세요:

```bash
# 원격 저장소 추가 (URL을 실제 저장소 URL로 변경)
git remote add origin https://github.com/사용자명/저장소명.git

# 모든 파일 푸시
git branch -M main
git push -u origin main
```

## 3단계: 다른 컴퓨터에서 클론하기

다른 컴퓨터에서 다음 명령어로 프로젝트를 가져올 수 있습니다:

```bash
git clone https://github.com/사용자명/저장소명.git
cd 저장소명
```

## 주의사항

- `.gitignore` 파일에 의해 다음 항목들은 업로드되지 않습니다:
  - `venv/` (Python 가상환경)
  - `node_modules/` (Node.js 패키지)
  - `bot_status_*.json` (상태 파일)
  - `kick_token.json`, `kick_tokens.json` (토큰 파일)
  - `*.log` (로그 파일)
  - `dist/` (빌드 결과물)

다른 컴퓨터에서 작업할 때는:
1. Python 프로젝트: `pip install -r requirements.txt` 실행
2. Node.js 프로젝트: `npm install` 실행

