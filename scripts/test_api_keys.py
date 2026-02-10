#!/usr/bin/env python3
"""
API Key 測試腳本 - 驗證 YouTube API 與 Gemini API

用法: python scripts/test_api_keys.py [API_KEY]
或設定環境變數: export GOOGLE_API_KEY=your_key && python scripts/test_api_keys.py
"""
import json
import os
import sys

API_KEY = os.environ.get("GOOGLE_API_KEY") or (sys.argv[1] if len(sys.argv) > 1 else "")


def test_youtube_api():
    """測試 YouTube Data API v3"""
    import urllib.request
    import urllib.error

    try:
        url = (
            "https://www.googleapis.com/youtube/v3/channels"
            f"?part=snippet,statistics&id=UC_x5XG1OV2P6uZZ5FSM9Ttw&key={API_KEY}"
        )
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=10) as r:
            result = json.loads(r.read().decode())
        if result.get("items"):
            channel = result["items"][0]
            print("✅ YouTube API: 成功")
            print(f"   頻道: {channel['snippet']['title']}")
            return True
        print("⚠️ YouTube API: 回傳空結果（可能是額度或權限）")
        return False
    except urllib.error.HTTPError as e:
        body = e.read().decode() if e.fp else ""
        if e.code == 403 or "API key" in body or "invalid" in body.lower():
            if "API_KEY_SERVICE_BLOCKED" in body or "youtube" in body.lower():
                print("❌ YouTube API: 失敗 - 此 key 為 Gemini 專用，未啟用 YouTube Data API v3")
            else:
                print("❌ YouTube API: 失敗 - 此 key 未啟用 YouTube Data API v3 或無效")
        else:
            print(f"❌ YouTube API: 失敗 - HTTP {e.code}: {body[:150]}")
        return False
    except Exception as e:
        print(f"❌ YouTube API: 失敗 - {e}")
        return False


def test_gemini_api():
    """測試 Gemini API (使用 REST)"""
    import urllib.request
    import urllib.error

    data = json.dumps({
        "contents": [{"parts": [{"text": "Say hello in one word."}]}]
    }).encode()

    last_error = None
    for model in ["gemini-2.0-flash", "gemini-2.5-flash", "gemini-1.5-flash", "gemini-pro"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}"
            req = urllib.request.Request(url, data=data, method="POST")
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req, timeout=15) as r:
                result = json.loads(r.read().decode())
                if "candidates" in result and result["candidates"]:
                    print("✅ Gemini API: 成功")
                    text = result["candidates"][0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    print(f"   模型: {model}, 回覆: {text.strip()[:50]}")
                    return True
        except urllib.error.HTTPError as e:
            body = e.read().decode() if e.fp else ""
            last_error = (e.code, body[:200])
            if "404" in str(e):
                continue  # 模型不存在，嘗試下一個
            if e.code == 429:
                print("✅ Gemini API: Key 有效（但免費額度已用盡 429）")
                return True
            if "403" in str(e) or "API key" in body or "invalid" in body.lower():
                print("❌ Gemini API: 失敗 - 此 key 未啟用 Generative Language API")
                return False
        except Exception as e:
            last_error = (None, str(e))

    print(f"❌ Gemini API: 失敗 - {last_error}")
    return False


if __name__ == "__main__":
    if not API_KEY:
        print("用法: python test_api_keys.py YOUR_API_KEY")
        print("或: export GOOGLE_API_KEY=your_key && python test_api_keys.py")
        sys.exit(1)
    print("=" * 50)
    print("API Key 測試")
    print("=" * 50)
    print()
    yt_ok = test_youtube_api()
    print()
    gem_ok = test_gemini_api()
    print()
    print("=" * 50)
    if yt_ok and gem_ok:
        print("兩者皆可用 → 可將同一 key 填入 YOUTUBE_API_KEY 和 GOOGLE_API_KEY")
    elif gem_ok:
        print("僅 Gemini 可用 → 填 GOOGLE_API_KEY，需另申請 YouTube API key")
    elif yt_ok:
        print("僅 YouTube 可用 → 填 YOUTUBE_API_KEY，Gemini 需用 AI Studio 的 key")
    else:
        print("兩者皆不可用 → 請到 GCP Console 檢查 API 啟用狀態")
    print("=" * 50)
    sys.exit(0 if (yt_ok or gem_ok) else 1)
