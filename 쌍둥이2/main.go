/*
Butterski/kick-fake-views (2025-09-19, Go 기반)
- 프록시 지원
- Docker 컨테이너화
- 동시 연결 관리
- 구조화된 로깅
*/
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"os"
	"sync"
	"time"

	"github.com/gorilla/websocket"
	"golang.org/x/net/proxy"
)

type Config struct {
	ChannelURL  string   `json:"channel_url"`
	ChannelID   int      `json:"channel_id"`
	ChannelName string   `json:"channel_name"`
	TargetBots  int      `json:"target_bots"`
	ProxyFile   string   `json:"proxy_file"`
	Concurrent  int      `json:"concurrent"`
}

type Bot struct {
	ID          int
	Proxy       string
	Active      bool
	ConnectedAt time.Time
}

type KickViewbot struct {
	config           Config
	proxies          []string
	bots             []*Bot
	activeConnections int
	mu               sync.Mutex
	logger           *log.Logger
}

func NewKickViewbot(config Config) *KickViewbot {
	return &KickViewbot{
		config:           config,
		bots:             make([]*Bot, 0),
		activeConnections: 0,
		logger:           log.New(os.Stdout, "[KickViewbot] ", log.LstdFlags),
	}
}

func (kv *KickViewbot) loadProxies() error {
	if kv.config.ProxyFile == "" {
		return nil
	}

	file, err := os.Open(kv.config.ProxyFile)
	if err != nil {
		return err
	}
	defer file.Close()

	scanner := bufio.NewScanner(file)
	for scanner.Scan() {
		proxy := scanner.Text()
		if proxy != "" {
			kv.proxies = append(kv.proxies, proxy)
		}
	}

	kv.logger.Printf("✅ 프록시 %d개 로드 완료", len(kv.proxies))
	return scanner.Err()
}

func (kv *KickViewbot) getViewerToken(proxyURL string) (string, error) {
	client := &http.Client{
		Timeout: 10 * time.Second,
	}

	// 프록시 설정
	if proxyURL != "" {
		dialer, err := proxy.SOCKS5("tcp", proxyURL, nil, proxy.Direct)
		if err != nil {
			return "", err
		}
		client.Transport = &http.Transport{
			Dial: dialer.Dial,
		}
	}

	req, err := http.NewRequest("GET", "https://websockets.kick.com/viewer/v1/token", nil)
	if err != nil {
		return "", err
	}

	req.Header.Set("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
	req.Header.Set("Origin", "https://kick.com")
	req.Header.Set("Referer", "https://kick.com/")

	resp, err := client.Do(req)
	if err != nil {
		return "", err
	}
	defer resp.Body.Close()

	if resp.StatusCode != 200 {
		return "", fmt.Errorf("토큰 획득 실패: %d", resp.StatusCode)
	}

	var result struct {
		Data struct {
			Token string `json:"token"`
		} `json:"data"`
	}

	if err := json.NewDecoder(resp.Body).Decode(&result); err != nil {
		return "", err
	}

	return result.Data.Token, nil
}

func (kv *KickViewbot) connectBot(botID int, proxyURL string) {
	bot := &Bot{
		ID:          botID,
		Proxy:       proxyURL,
		Active:      false,
		ConnectedAt: time.Time{},
	}

	kv.mu.Lock()
	kv.bots = append(kv.bots, bot)
	kv.mu.Unlock()

	// Viewer 토큰 획득
	viewerToken, err := kv.getViewerToken(proxyURL)
	if err != nil {
		kv.logger.Printf("❌ 봇 #%d 토큰 획득 실패: %v", botID, err)
		return
	}

	// WebSocket 연결
	wsURL := fmt.Sprintf("wss://websockets.kick.com/viewer/v1/connect?token=%s", viewerToken)
	
	dialer := websocket.Dialer{
		HandshakeTimeout: 10 * time.Second,
	}

	conn, _, err := dialer.Dial(wsURL, nil)
	if err != nil {
		kv.logger.Printf("❌ 봇 #%d 연결 실패: %v", botID, err)
		return
	}
	defer conn.Close()

	kv.mu.Lock()
	bot.Active = true
	bot.ConnectedAt = time.Now()
	kv.activeConnections++
	kv.mu.Unlock()

	kv.logger.Printf("✅ 봇 #%d 연결 성공! (활성: %d)", botID, kv.activeConnections)

	// Channel Handshake
	handshake := map[string]interface{}{
		"type": "channel_handshake",
		"data": map[string]interface{}{
			"message": map[string]interface{}{
				"channelId": kv.config.ChannelID,
			},
		},
	}

	handshakeJSON, _ := json.Marshal(handshake)
	if err := conn.WriteMessage(websocket.TextMessage, handshakeJSON); err != nil {
		kv.logger.Printf("❌ 봇 #%d handshake 실패: %v", botID, err)
		return
	}

	kv.logger.Printf("🤝 봇 #%d handshake 전송", botID)

	// Ping/Pong 루프
	ticker := time.NewTicker(30 * time.Second)
	defer ticker.Stop()

	for {
		select {
		case <-ticker.C:
			ping := map[string]string{"type": "ping"}
			pingJSON, _ := json.Marshal(ping)
			if err := conn.WriteMessage(websocket.TextMessage, pingJSON); err != nil {
				kv.logger.Printf("❌ 봇 #%d ping 실패: %v", botID, err)
				goto cleanup
			}
			kv.logger.Printf("💓 봇 #%d ping 전송", botID)

		default:
			// 메시지 수신 (타임아웃)
			conn.SetReadDeadline(time.Now().Add(60 * time.Second))
			_, _, err := conn.ReadMessage()
			if err != nil {
				if websocket.IsUnexpectedCloseError(err, websocket.CloseGoingAway, websocket.CloseAbnormalClosure) {
					kv.logger.Printf("❌ 봇 #%d 연결 종료: %v", botID, err)
				}
				goto cleanup
			}
		}
	}

cleanup:
	kv.mu.Lock()
	bot.Active = false
	kv.activeConnections--
	kv.mu.Unlock()
	kv.logger.Printf("📤 봇 #%d 연결 종료 (활성: %d)", botID, kv.activeConnections)
}

func (kv *KickViewbot) run() {
	kv.logger.Println("=" + string(make([]byte, 60)) + "=")
	kv.logger.Println("🎯 Butterski/kick-fake-views (Go 기반)")
	kv.logger.Printf("   채널: %s (ID: %d)", kv.config.ChannelName, kv.config.ChannelID)
	kv.logger.Printf("   목표: %d개 봇", kv.config.TargetBots)
	kv.logger.Println("=" + string(make([]byte, 60)) + "=")

	// 프록시 로드
	if kv.config.ProxyFile != "" {
		kv.logger.Println("\n1️⃣ 프록시 로드...")
		if err := kv.loadProxies(); err != nil {
			kv.logger.Printf("❌ 프록시 로드 실패: %v", err)
		}
	}

	// 봇 연결
	kv.logger.Printf("\n2️⃣ 봇 %d개 연결 시작...\n", kv.config.TargetBots)

	semaphore := make(chan struct{}, kv.config.Concurrent)
	var wg sync.WaitGroup

	for i := 0; i < kv.config.TargetBots; i++ {
		wg.Add(1)
		semaphore <- struct{}{} // 세마포어 획득

		go func(botID int) {
			defer wg.Done()
			defer func() { <-semaphore }() // 세마포어 해제

			proxyURL := ""
			if len(kv.proxies) > 0 {
				proxyURL = kv.proxies[botID%len(kv.proxies)]
			}

			kv.connectBot(botID+1, proxyURL)
		}(i)

		time.Sleep(1 * time.Second) // 간격 대기
	}

	wg.Wait()

	// 결과 출력
	kv.logger.Println("\n" + "=" + string(make([]byte, 60)) + "=")
	kv.logger.Println("📊 최종 결과")
	kv.logger.Println("=" + string(make([]byte, 60)) + "=")
	kv.mu.Lock()
	activeCount := 0
	for _, bot := range kv.bots {
		if bot.Active {
			activeCount++
		}
	}
	kv.mu.Unlock()
	kv.logger.Printf("   활성 연결: %d", activeCount)
	kv.logger.Printf("   성공한 연결: %d", len(kv.bots))
	kv.logger.Println("=" + string(make([]byte, 60)) + "=")
}

func main() {
	config := Config{
		ChannelURL:  "https://kick.com/ggmmm1",
		ChannelID:   0, // 런타임에 조회
		ChannelName: "ggmmm1",
		TargetBots:  250,
		ProxyFile:   "proxies.txt",
		Concurrent:  10,
	}

	// config.json에서 설정 로드 (선택사항)
	if data, err := os.ReadFile("config.json"); err == nil {
		json.Unmarshal(data, &config)
	}

	bot := NewKickViewbot(config)
	bot.run()
}

