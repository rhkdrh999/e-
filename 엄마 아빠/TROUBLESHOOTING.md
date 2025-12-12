# 문제 해결 가이드

## "Failed to fetch" 오류 해결 방법

### 1. 백엔드 서버가 실행 중인지 확인

**Windows PowerShell:**
```powershell
# 포트 5000이 사용 중인지 확인
netstat -ano | findstr :5000
```

**macOS/Linux:**
```bash
lsof -i :5000
```

### 2. 백엔드 서버 시작

프로젝트 루트 디렉토리에서:

```bash
# 가상환경 활성화
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# 또는
source venv/bin/activate     # macOS/Linux

# 백엔드 서버 실행
python CORRECT_2222_VIEWBOT.py
```

서버가 정상적으로 시작되면 다음과 같은 메시지가 표시됩니다:
```
🚀 Flask 서버 시작: http://0.0.0.0:5000
```

### 3. 프론트엔드에서 백엔드 연결 확인

브라우저 개발자 도구 (F12)를 열고 Console 탭에서 다음을 확인:

1. **네트워크 탭**에서 `http://localhost:5000/urls` 요청이 실패하는지 확인
2. **Console 탭**에서 에러 메시지 확인

### 4. 일반적인 문제 해결

#### 문제: 포트가 이미 사용 중
```bash
# Windows: 프로세스 종료
netstat -ano | findstr :5000
taskkill /PID <PID번호> /F

# macOS/Linux: 프로세스 종료
lsof -ti:5000 | xargs kill -9
```

#### 문제: CORS 오류
백엔드의 `CORRECT_2222_VIEWBOT.py` 파일에서 CORS 설정이 올바른지 확인:
```python
from flask_cors import CORS
CORS(app, resources={
    r"/api/*": {"origins": "*"},
    r"/*": {"origins": "*"}
})
```

#### 문제: 방화벽 차단
Windows 방화벽에서 포트 5000이 허용되어 있는지 확인하거나, 방화벽을 일시적으로 비활성화하여 테스트

### 5. 빠른 확인 체크리스트

- [ ] Python 가상환경이 활성화되어 있는가?
- [ ] 백엔드 서버가 실행 중인가? (`http://localhost:5000/urls` 접속 테스트)
- [ ] 프론트엔드가 실행 중인가? (`http://localhost:5173` 접속 테스트)
- [ ] 브라우저 콘솔에 CORS 오류가 없는가?
- [ ] 네트워크 탭에서 요청이 200 OK로 응답하는가?

### 6. 수동 테스트

브라우저에서 직접 접속하여 테스트:

1. **URL 목록 조회:**
   ```
   http://localhost:5000/urls
   ```
   응답: `{"urls": []}` 또는 URL 목록

2. **상태 조회:**
   ```
   http://localhost:5000/status
   ```
   응답: 상태 배열 또는 에러 메시지

### 7. 로그 확인

백엔드 서버 콘솔에서 에러 메시지를 확인하세요. 일반적인 오류:
- `Address already in use`: 포트가 이미 사용 중
- `ModuleNotFoundError`: 필요한 패키지가 설치되지 않음
- `Connection refused`: 서버가 시작되지 않음

