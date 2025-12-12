import React, { useEffect, useState, useCallback } from "react";

const API_BASE_URL = "http://localhost:5000";

function percent(val) {
  return (val * 100).toFixed(1) + "%";
}

function getAvatar(channel) {
  return `https://ui-avatars.com/api/?name=${encodeURIComponent(channel)}&background=ff0000&color=fff&bold=true&size=96`;
}

// 버튼 공통 스타일 (크기 완전 통일 - 모든 버튼 동일한 크기)
const buttonBaseStyle = {
  width: "120px",           // 고정 너비
  height: "40px",           // 고정 높이
  padding: "0",             // padding 제거 (width/height로 크기 제어)
  fontSize: 16,
  fontWeight: 700,
  border: "none",
  borderRadius: 8,
  cursor: "pointer",
  transition: "all 0.2s ease",
  textAlign: "center",
  display: "flex",
  alignItems: "center",
  justifyContent: "center",
  boxSizing: "border-box"
};

// 버튼 색상 (각각 다르게)
const buttonColors = {
  register: "#0077ff",      // 등록: 파란색
  unregister: "#ff8800",    // 등록해지: 주황색
  start: "#00cc00",         // 시작: 초록색
  stop: "#ff0000"           // 정지: 빨간색
};

// 타임아웃 헬퍼 함수
const createTimeoutSignal = (timeoutMs) => {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);
  return { signal: controller.signal, cleanup: () => clearTimeout(timeoutId) };
};

// API 호출 함수들 (React 베스트 프랙티스: 관심사 분리)
const api = {
  async getUrls() {
    const { signal, cleanup } = createTimeoutSignal(5000);
    try {
      const response = await fetch(`${API_BASE_URL}/urls`, {
        method: "GET",
        headers: { "Content-Type": "application/json" },
        signal
      });
      cleanup();
      if (!response.ok) {
        throw new Error(`서버 오류 (${response.status}): ${response.statusText}`);
      }
      const data = await response.json();
      return data.urls || [];
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요. (${API_BASE_URL})`);
      }
      throw error;
    }
  },

  async getStatus() {
    const { signal, cleanup } = createTimeoutSignal(5000);
    try {
      const response = await fetch(`${API_BASE_URL}/status`, {
        method: "GET",
        headers: { "Content-Type": "application/json" },
        signal
      });
      cleanup();
      if (!response.ok) {
        throw new Error(`서버 오류 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요. (${API_BASE_URL})`);
      }
      throw error;
    }
  },

  async startViewbot(url) {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `시작 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  },

  async stopViewbot(url) {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/stop`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `정지 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  },

  async addUrl(url) {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/add-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `URL 추가 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  },

  async removeUrl(url) {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/remove-url`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `URL 제거 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  },

  async startAll() {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ all: true }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `전체 시작 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  },

  async stopAll() {
    const { signal, cleanup } = createTimeoutSignal(10000);
    try {
      const response = await fetch(`${API_BASE_URL}/stop`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ all: true }),
        signal
      });
      cleanup();
      if (!response.ok) {
        const error = await response.json().catch(() => ({ error: response.statusText }));
        throw new Error(error.error || `전체 정지 실패 (${response.status}): ${response.statusText}`);
      }
      return await response.json();
    } catch (error) {
      cleanup();
      if (error.name === 'AbortError' || error.name === 'TypeError' || error.message.includes('fetch')) {
        throw new Error(`백엔드 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.`);
      }
      throw error;
    }
  }
};

export default function ViewbotYouTubeStyle() {
  const [data, setData] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [inputs, setInputs] = useState(Array(30).fill(""));
  const admin = true; // 어드민 권한(하드코딩)
  const [globalStopCountdown, setGlobalStopCountdown] = useState(null); // 전체 정지 카운트다운
  const [slotStopCountdowns, setSlotStopCountdowns] = useState(Array(30).fill(null));

  // 데이터 페칭 함수 (useCallback으로 최적화)
  const fetchData = useCallback(async () => {
    try {
      setError(null);
      const urls = await api.getUrls();
      const statusArr = await api.getStatus();
      
      const slots = Array.from({ length: 30 }, (_, i) => {
        const found = statusArr.find((row) => row.url === urls[i]);
        return found || (urls[i] ? { url: urls[i], channel_name: "-", channel_id: 0, active: 0, success: 0, fail: 0, progress: 0 } : null);
      });
      setData(slots);
    } catch (err) {
      console.error("❌ 데이터 가져오기 실패:", err);
      console.error("에러 상세:", {
        message: err.message,
        name: err.name,
        stack: err.stack
      });
      // 네트워크 오류인 경우에만 에러 표시 (연결 실패 시)
      if (err.message && (err.message.includes('연결할 수 없습니다') || err.message.includes('fetch'))) {
        setError(err.message);
      } else {
        // 다른 오류는 조용히 처리 (서버가 시작 중일 수 있음)
        console.warn("⚠️ 데이터 가져오기 실패 (재시도 중):", err.message);
      }
    }
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const handleStart = async (url, idx) => {
    setLoading(true);
    setError(null);
    try {
      await api.startViewbot(url);
      // 성공 시 데이터 새로고침
      await fetchData();
    } catch (err) {
      console.error("Failed to start viewbot:", err);
      setError(err.message);
      alert(`시작 실패: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };
  // 안전 정지(개별) - 10초 카운트다운
  const handleStop = (url, idx) => {
    if (slotStopCountdowns[idx] !== null) return; // 이미 카운트다운 중이면 무시
    
    let count = 10;
    setSlotStopCountdowns(prev => {
      const arr = [...prev];
      arr[idx] = count;
      return arr;
    });
    
    const timer = setInterval(() => {
      count -= 1;
      setSlotStopCountdowns(prev => {
        const arr = [...prev];
        arr[idx] = count;
        return arr;
      });
      
      if (count <= 0) {
        clearInterval(timer);
        setSlotStopCountdowns(prev => {
          const arr = [...prev];
          arr[idx] = null;
          return arr;
        });
        
        // 정지 API 호출
        setLoading(true);
        setError(null);
        api.stopViewbot(url)
          .then(() => {
            // 성공 시 데이터 새로고침
            return fetchData();
          })
          .catch((err) => {
            console.error("Failed to stop viewbot:", err);
            setError(err.message);
            alert(`정지 실패: ${err.message}`);
          })
          .finally(() => setLoading(false));
      }
    }, 1000);
  };

  // 전체 시작
  const handleStartAll = async () => {
    setLoading(true);
    setError(null);
    try {
      await api.startAll();
      await fetchData();
    } catch (err) {
      console.error("Failed to start all viewbots:", err);
      setError(err.message);
      alert(`전체 시작 실패: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 전체 정지(카운트다운, 모든 슬롯 안전종료)
  const handleStopAll = () => {
    let count = 10;
    setGlobalStopCountdown(count);
    // 모든 슬롯 카운트다운 시작
    setSlotStopCountdowns(Array(30).fill(count));
    
    const timer = setInterval(() => {
      count -= 1;
      setGlobalStopCountdown(count);
      setSlotStopCountdowns(Array(30).fill(count > 0 ? count : null));
      
      if (count <= 0) {
        clearInterval(timer);
        setGlobalStopCountdown(null);
        setSlotStopCountdowns(Array(30).fill(null));
        
        // 정지 API 호출
        setLoading(true);
        setError(null);
        api.stopAll()
          .then(() => {
            return fetchData();
          })
          .catch((err) => {
            console.error("Failed to stop all viewbots:", err);
            setError(err.message);
            alert(`전체 정지 실패: ${err.message}`);
          })
          .finally(() => setLoading(false));
      }
    }, 1000);
  };

  // URL 입력 변경
  const handleInputChange = (idx, value) => {
    setInputs((prev) => {
      const arr = [...prev];
      arr[idx] = value;
      return arr;
    });
  };

  // URL 추가
  const handleAddUrl = async (idx) => {
    const url = inputs[idx].trim();
    if (!url) {
      alert("URL을 입력하세요.");
      return;
    }
    
    setLoading(true);
    setError(null);
    try {
      await api.addUrl(url);
      alert("등록 완료 입니다.");
      setInputs((prev) => {
        const arr = [...prev];
        arr[idx] = "";
        return arr;
      });
      // 등록 후 즉시 새로고침
      await fetchData();
    } catch (err) {
      console.error("Failed to add URL:", err);
      setError(err.message);
      alert(`URL 등록 실패: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  // 전체 뷰수(실시간 합계)
  const totalViews = data.reduce((sum, row) => sum + (row && row.active ? row.active : 0), 0);

  // TODO: 어드민 페이지 분리 및 어드민 백엔드 구현 필요 (예: /admin 주소에서만 전체 제어, 전체 상태, 전체 로그 등)

  return (
    <div style={{
      background: "#fafafa",
      minHeight: "100vh",
      width: "100vw",
      padding: "40px 0 0 0",
      fontFamily: "Roboto, Arial, sans-serif",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "flex-start"
    }}>
      <style>{`
        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.7; }
        }
        /* 모든 버튼 크기 강제 통일 - 레이아웃 완전 안정화 */
        button {
          width: 120px !important;
          height: 40px !important;
          min-width: 120px !important;
          max-width: 120px !important;
          min-height: 40px !important;
          max-height: 40px !important;
          padding: 0 !important;
          margin: 0 !important;
          box-sizing: border-box !important;
          display: inline-flex !important;
          align-items: center !important;
          justify-content: center !important;
          flex-shrink: 0 !important;
          flex-grow: 0 !important;
          vertical-align: middle !important;
          white-space: nowrap !important;
          overflow: hidden !important;
          text-overflow: ellipsis !important;
        }
        button:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 4px 8px rgba(0,0,0,0.2);
        }
        button:active:not(:disabled) {
          transform: translateY(0);
        }
        /* 버튼 컨테이너 안정화 */
        div[style*="display: flex"][style*="gap"] {
          align-items: center !important;
          height: 40px !important;
          min-height: 40px !important;
          max-height: 40px !important;
        }
        /* 그리드 카드 완전 고정 - 레이아웃 흔들림 완전 제거 */
        div[style*="display: grid"] > div {
          height: 370px !important;
          min-height: 370px !important;
          max-height: 370px !important;
          overflow: hidden !important;
          position: relative !important;
        }
        /* 모든 카드 내부 요소 고정 */
        div[style*="display: grid"] > div > div {
          flex-shrink: 0 !important;
        }
        /* 텍스트 오버플로우 방지 */
        * {
          box-sizing: border-box !important;
        }
        /* 레이아웃 완전 고정 */
        body, html {
          overflow-x: hidden !important;
          margin: 0 !important;
          padding: 0 !important;
        }
        /* 카드 내부 스크롤 방지 */
        div[style*="height: 370px"] {
          position: relative !important;
          overflow: hidden !important;
        }
        /* 모든 flex 컨테이너 고정 */
        div[style*="display: flex"] {
          flex-shrink: 0 !important;
        }
        /* 버튼 컨테이너 완전 고정 */
        div[style*="display: flex"][style*="gap"] {
          height: 40px !important;
          min-height: 40px !important;
          max-height: 40px !important;
          flex-shrink: 0 !important;
        }
      `}</style>
      <div style={{
        width: "100%",
        textAlign: "center",
        fontFamily: "cursive, 'Brush Script MT', 'Comic Sans MS', Arial",
        fontSize: 44,
        color: "#ff0000",
        fontWeight: 700,
        marginBottom: 0,
        letterSpacing: 1.5
      }}>
        Cent's Magical Views
      </div>
      <h2 style={{ color: "#222", textAlign: "center", marginBottom: 10, fontWeight: 900, letterSpacing: -1, fontSize: 38 }}>
        <span style={{ color: "#ff0000", fontSize: 36, verticalAlign: "middle" }}>●</span> Kick.com Viewbot 대시보드
      </h2>
      {error && (
        <div style={{ 
          color: "#fff", 
          background: "#ff4444", 
          fontWeight: 700, 
          fontSize: 16, 
          marginBottom: 12, 
          borderRadius: 8, 
          padding: "12px 24px",
          textAlign: "center",
          maxWidth: "800px",
          margin: "0 auto 12px auto"
        }}>
          <div style={{ marginBottom: 8 }}>⚠️ 오류: {error}</div>
          <div style={{ fontSize: 14, fontWeight: 400, opacity: 0.9 }}>
            해결 방법: 백엔드 서버가 실행 중인지 확인하세요.<br/>
            <code style={{ background: "rgba(0,0,0,0.2)", padding: "2px 6px", borderRadius: 4 }}>
              python CORRECT_2222_VIEWBOT.py
            </code>
          </div>
        </div>
      )}
      <div style={{ color: "#fff", background: "#ff0000", fontWeight: 900, fontSize: 30, marginBottom: 18, borderRadius: 12, padding: "8px 36px" }}>
        실시간 전체 뷰수: {totalViews}
      </div>
      {admin && (
        <div style={{ display: "flex", gap: 16, marginBottom: 24, justifyContent: "center", alignItems: "center" }}>
          <button
            onClick={handleStartAll}
            disabled={loading || globalStopCountdown !== null}
            style={{
              ...buttonBaseStyle,
              background: buttonColors.start,
              color: "#fff",
              opacity: loading || globalStopCountdown !== null ? 0.5 : 1,
              cursor: loading || globalStopCountdown !== null ? "not-allowed" : "pointer"
            }}
          >전체 시작</button>
          <button
            onClick={handleStopAll}
            disabled={loading || globalStopCountdown !== null}
            style={{
              ...buttonBaseStyle,
              background: buttonColors.stop,
              color: "#fff",
              opacity: loading || globalStopCountdown !== null ? 0.5 : 1,
              cursor: loading || globalStopCountdown !== null ? "not-allowed" : "pointer"
            }}
          >전체 정지</button>
          {globalStopCountdown !== null && (
            <span style={{ color: "#ff0000", fontWeight: 900, fontSize: 20, marginLeft: 18 }}>
              전체 정지 카운트다운: {globalStopCountdown}
            </span>
          )}
        </div>
      )}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(5, 1fr)",
        gridAutoRows: "380px",  // 고정 행 높이 (카드 높이 + gap)
        gap: 10,
        width: "100%",
        maxWidth: 1800,
        margin: "0 auto",
        justifyItems: "stretch",
        alignItems: "stretch"
      }}>
        {Array.from({ length: 30 }).map((_, idx) => {
          const row = data[idx];
          if (!row) {
            // 등록 해지 함수
            const handleRemoveUrl = async (idx) => {
              const url = inputs[idx].trim();
              if (!url) {
                alert("URL을 입력하세요.");
                return;
              }
              
              setLoading(true);
              setError(null);
              try {
                await api.removeUrl(url);
                alert("등록 해지 완료 입니다.");
                setInputs((prev) => {
                  const arr = [...prev];
                  arr[idx] = "";
                  return arr;
                });
                await fetchData();
              } catch (err) {
                console.error("Failed to remove URL:", err);
                setError(err.message);
                alert(`URL 등록해지 실패: ${err.message}`);
              } finally {
                setLoading(false);
              }
            };
            return (
              <div key={idx} style={{
                background: "#f5f5f5",
                borderRadius: 18,
                height: "370px",  // 고정 높이
                width: "100%",
                minWidth: 0,
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                justifyContent: "flex-start",
                color: "#bbb",
                fontSize: 22,
                fontWeight: 700,
                border: "2px dashed #ddd",
                padding: "20px",
                boxSizing: "border-box",
                overflow: "hidden"
              }}>
                <input
                  type="text"
                  placeholder="Kick.com 채널 URL 입력"
                  value={inputs[idx]}
                  onChange={e => handleInputChange(idx, e.target.value)}
                  onKeyDown={e => { if (e.key === "Enter") handleAddUrl(idx); }}
                  style={{
                    width: "90%",
                    height: "45px",
                    padding: "12px 14px",
                    borderRadius: 10,
                    border: "1.5px solid #ccc",
                    fontSize: 16,
                    marginBottom: 12,
                    flexShrink: 0,
                    boxSizing: "border-box"
                  }}
                />
                <div style={{ 
                  display: "flex", 
                  gap: 10, 
                  marginBottom: 12, 
                  justifyContent: "center", 
                  flexWrap: "nowrap",
                  alignItems: "center",
                  height: "40px",
                  flexShrink: 0
                }}>
                  <button
                    onClick={() => handleAddUrl(idx)}
                    disabled={loading}
                    style={{
                      ...buttonBaseStyle,
                      background: buttonColors.register,
                      color: "#fff",
                      opacity: loading ? 0.5 : 1,
                      cursor: loading ? "not-allowed" : "pointer"
                    }}
                  >등록</button>
                  <button
                    onClick={() => handleRemoveUrl(idx)}
                    disabled={loading}
                    style={{
                      ...buttonBaseStyle,
                      background: buttonColors.unregister,
                      color: "#fff",
                      opacity: loading ? 0.5 : 1,
                      cursor: loading ? "not-allowed" : "pointer"
                    }}
                  >등록해지</button>
                </div>
                <div style={{ 
                  display: "flex", 
                  justifyContent: "center", 
                  gap: 10, 
                  marginTop: 0,
                  alignItems: "center",
                  height: "40px",
                  flexShrink: 0
                }}>
                  <button
                    disabled
                    style={{
                      ...buttonBaseStyle,
                      background: buttonColors.start,
                      color: "#fff",
                      opacity: 0.5,
                      cursor: "not-allowed"
                    }}
                  >시작</button>
                  <button
                    disabled
                    style={{
                      ...buttonBaseStyle,
                      background: buttonColors.stop,
                      color: "#fff",
                      opacity: 0.5,
                      cursor: "not-allowed"
                    }}
                  >정지</button>
                </div>
                <div style={{ 
                  marginTop: 12, 
                  fontSize: 14, 
                  color: "#bbb", 
                  fontWeight: 400, 
                  textAlign: "center",
                  height: "20px",
                  flexShrink: 0
                }}>
                  <span>슬롯 정보 없음</span>
                </div>
              </div>
            );
          }
          return (
            <div key={row.url} style={{
              background: "#fff",
              borderRadius: 18,
              height: "370px",  // 고정 높이
              width: "100%",
              minWidth: 0,
              boxShadow: "0 2px 12px #0002",
              color: "#222",
              padding: 0,
              overflow: "hidden",
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              boxSizing: "border-box"
            }}>
              <div style={{
                display: "flex",
                alignItems: "center",
                padding: "24px 24px 10px 24px",
                height: "70px",
                flexShrink: 0,
                overflow: "hidden"
              }}>
                <img
                  src={getAvatar(row.channel_name)}
                  alt={row.channel_name}
                  style={{
                    width: 48,
                    height: 48,
                    borderRadius: "50%",
                    marginRight: 14,
                    border: "2px solid #ff0000",
                    flexShrink: 0
                  }}
                />
                <div style={{ 
                  flex: 1,
                  minWidth: 0,
                  overflow: "hidden"
                }}>
                  <div style={{ 
                    fontWeight: 700, 
                    fontSize: 17, 
                    marginBottom: 2,
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis"
                  }}>{row.channel_name}</div>
                  <a
                    href={row.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{ 
                      color: "#888", 
                      fontSize: 13, 
                      textDecoration: "none",
                      whiteSpace: "nowrap",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      display: "block"
                    }}
                  >{row.url.replace(/^https?:\/\//, "")}</a>
                </div>
              </div>
              <div style={{ 
                padding: "0 24px 18px 24px", 
                height: "280px",
                display: "flex", 
                flexDirection: "column", 
                justifyContent: "space-between",
                flexShrink: 0,
                overflow: "hidden"
              }}>
                {/* 매칭율, 성공, 생성, 전체뷰 등 */}
                <div style={{ 
                  margin: "0 0 8px 0", 
                  height: "30px",
                  flexShrink: 0
                }}>
                  <div style={{ background: "#eee", borderRadius: 10, height: 18, overflow: "hidden" }}>
                    <div style={{ width: percent(row.progress / 100), background: "#ff0000", height: "100%", transition: "width 0.5s" }} />
                  </div>
                  <span style={{ fontSize: 15, color: "#ff0000", fontWeight: 700, marginLeft: 8 }}>{percent(row.progress / 100)}</span>
                </div>
                <div style={{ 
                  display: "flex", 
                  flexDirection: "column", 
                  gap: 4, 
                  fontSize: 16, 
                  margin: "8px 0",
                  height: "100px",
                  flexShrink: 0,
                  overflow: "hidden"
                }}>
                  <span style={{ height: "22px", lineHeight: "22px", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    ① 성공: <b style={{ color: "#0f0", fontSize: 18 }}>{row.success}</b>
                  </span>
                  <span style={{ height: "22px", lineHeight: "22px", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    ② 생성: <b style={{ color: "#ffd600", fontSize: 18 }}>{row.active}</b>
                  </span>
                  <span style={{ height: "22px", lineHeight: "22px", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    ③ 매칭: <b style={{ color: "#0077ff", fontSize: 18 }}>
                      {row.active > 0 ? ((row.success / row.active) * 100).toFixed(1) : 0}%
                    </b>
                  </span>
                  <span style={{ height: "22px", lineHeight: "22px", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    ④ 뷰수: <b style={{ color: "#ff0000", fontSize: 18 }}>{row.active}</b>
                  </span>
                </div>
                <div style={{ 
                  display: "flex", 
                  flexDirection: "column", 
                  gap: 8, 
                  marginTop: 10,
                  alignItems: "center",
                  height: "100px",
                  flexShrink: 0,
                  justifyContent: "center"
                }}>
                  {/* 시작/정지 버튼 */}
                  <div style={{ 
                    display: "flex", 
                    justifyContent: "center", 
                    gap: 10,
                    alignItems: "center",
                    height: "40px",
                    width: "100%",
                    flexShrink: 0
                  }}>
                    <button
                      onClick={() => handleStart(row.url, idx)}
                      disabled={loading || slotStopCountdowns[idx] !== null}
                      style={{
                        ...buttonBaseStyle,
                        background: buttonColors.start,
                        color: "#fff",
                        opacity: loading || slotStopCountdowns[idx] !== null ? 0.5 : 1,
                        cursor: loading || slotStopCountdowns[idx] !== null ? "not-allowed" : "pointer"
                      }}
                    >{loading ? "시작중..." : "시작"}</button>
                    <button
                      onClick={() => handleStop(row.url, idx)}
                      disabled={loading || slotStopCountdowns[idx] !== null}
                      style={{
                        ...buttonBaseStyle,
                        background: buttonColors.stop,
                        color: "#fff",
                        opacity: loading || slotStopCountdowns[idx] !== null ? 0.7 : 1,
                        cursor: slotStopCountdowns[idx] !== null ? "not-allowed" : "pointer",
                        animation: slotStopCountdowns[idx] !== null ? "pulse 1s infinite" : "none"
                      }}
                    >
                      {slotStopCountdowns[idx] !== null ? `정지중 ${slotStopCountdowns[idx]}` : "정지"}
                    </button>
                  </div>
                  {/* URL 등록해지 버튼 */}
                  <div style={{ 
                    display: "flex", 
                    justifyContent: "center",
                    alignItems: "center",
                    height: "40px",
                    width: "100%",
                    flexShrink: 0
                  }}>
                    <button
                      onClick={async () => {
                        setLoading(true);
                        setError(null);
                        try {
                          await api.removeUrl(row.url);
                          alert("등록 해지 완료 입니다.");
                          await fetchData();
                        } catch (err) {
                          console.error("Failed to remove URL:", err);
                          setError(err.message);
                          alert(`URL 등록해지 실패: ${err.message}`);
                        } finally {
                          setLoading(false);
                        }
                      }}
                      disabled={loading || slotStopCountdowns[idx] !== null}
                      style={{
                        ...buttonBaseStyle,
                        background: buttonColors.unregister,
                        color: "#fff",
                        opacity: loading || slotStopCountdowns[idx] !== null ? 0.5 : 1,
                        cursor: loading || slotStopCountdowns[idx] !== null ? "not-allowed" : "pointer"
                      }}
                    >등록해지</button>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
