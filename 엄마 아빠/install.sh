#!/bin/bash
# Kick.com Viewbot 설치 스크립트 (macOS/Linux)
# 2025년 10월 기준

echo "========================================"
echo "Kick.com Viewbot 설치 스크립트"
echo "========================================"
echo ""

# Python 버전 확인
echo "[1/6] Python 버전 확인 중..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1)
    echo "✓ $PYTHON_VERSION"
    
    # Python 3.10 이상인지 확인
    PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
    PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
    
    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
        echo "✗ Python 3.10 이상이 필요합니다."
        exit 1
    fi
else
    echo "✗ Python이 설치되어 있지 않습니다."
    echo "  https://www.python.org/downloads/ 에서 Python을 설치하세요."
    exit 1
fi

# Node.js 버전 확인
echo "[2/6] Node.js 버전 확인 중..."
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version 2>&1)
    echo "✓ Node.js $NODE_VERSION"
    
    # Node.js 18 이상인지 확인
    NODE_MAJOR=$(node -p "process.version.match(/^v(\d+)/)[1]")
    if [ "$NODE_MAJOR" -lt 18 ]; then
        echo "✗ Node.js 18.0 이상이 필요합니다."
        exit 1
    fi
else
    echo "✗ Node.js가 설치되어 있지 않습니다."
    echo "  https://nodejs.org/ 에서 Node.js를 설치하세요."
    exit 1
fi

# Python 가상환경 생성
echo "[3/6] Python 가상환경 생성 중..."
if [ -d "venv" ]; then
    echo "✓ 가상환경이 이미 존재합니다."
else
    python3 -m venv venv
    if [ $? -eq 0 ]; then
        echo "✓ 가상환경 생성 완료"
    else
        echo "✗ 가상환경 생성 실패"
        exit 1
    fi
fi

# Python 의존성 설치
echo "[4/6] Python 의존성 설치 중..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -eq 0 ]; then
    echo "✓ Python 의존성 설치 완료"
else
    echo "✗ Python 의존성 설치 실패"
    exit 1
fi

# 환경 변수 파일 생성
echo "[5/6] 환경 변수 파일 설정 중..."
if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        echo "✓ .env 파일 생성 완료 (.env.example을 복사)"
        echo "  .env 파일을 열어 필요한 값들을 수정하세요."
    else
        echo "⚠ .env.example 파일이 없습니다."
    fi
else
    echo "✓ .env 파일이 이미 존재합니다."
fi

# React 프론트엔드 의존성 설치
echo "[6/6] React 프론트엔드 의존성 설치 중..."
cd designbot
if [ -f "package.json" ]; then
    npm install
    if [ $? -eq 0 ]; then
        echo "✓ React 의존성 설치 완료"
    else
        echo "✗ React 의존성 설치 실패"
        cd ..
        exit 1
    fi
else
    echo "✗ package.json 파일을 찾을 수 없습니다."
    cd ..
    exit 1
fi
cd ..

echo ""
echo "========================================"
echo "설치 완료!"
echo "========================================"
echo ""
echo "다음 단계:"
echo "1. .env 파일을 열어 환경 변수를 설정하세요"
echo "2. kick_tokens.json 파일을 생성하고 토큰을 추가하세요"
echo "3. 백엔드 실행: python CORRECT_2222_VIEWBOT.py"
echo "4. 프론트엔드 실행: cd designbot && npm run dev"
echo ""

