# 🎵 Unofficial TikTok API Documentation

> **TL;DR:** A reverse-engineered implementation of TikTok's internal Web API. Allows you to **login via QR Code**, **fetch user likes/reposts**, and **download watermark-free videos**.

[![](https://img.shields.io/badge/Status-Experimental-orange.svg)](#) [![](https://img.shields.io/badge/Language-Any_HTTP_Client-green.svg)](#)

---

## 🚀 Quick Start (Python)

Get up and running in 30 seconds with the provided scripts.

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Login (SOTL)
Run the auth script. It will generate a **QR Code** in your terminal.
```bash
python auth.py
```
> **Action:** Scan the QR code with your TikTok mobile app (Profile -> Menu -> My QR Code -> Scan icon).
> **Result:** Saves your cookies to `session.json`.

### 3. Fetch Your Data
Once logged in, fetch your **Liked Videos** and **Reposts**:
```bash
python videos.py
```

### 4. Download a Video (No Watermark)
Download any video by ID (no login required):
```bash
# Example: python downloader.py <video_id>
python downloader.py 7330806746962808097
```

---

## 🛠️ Raw HTTP API (For Non-Python Users)

You can use **any HTTP client** (cURL, Postman, Node.js, Go, etc.) to interact with this API.

### 🔐 1. Authentication (SOTL Flow)

The login process mimics the official TikTok Web App.

**Core Concept:** You generate a link on the PC, the phone scans it to authorize the session.

#### Step 1: Get Initial Cookies
Before anything, visit the login page to get the CSRF token and `ttwid`.

```bash
# Request
curl "https://www.tiktok.com/login/" \
  -H "User-Agent: Mozilla/5.0 (Linux; Android 10; K)" 

# Response Headers (Save these cookies!)
# Set-Cookie: tt_csrf_token=...
# Set-Cookie: ttwid=...
```

#### Step 2: Get Auth Token
Request a login session.

```bash
# Request
curl "https://www.tiktok.com/passport/web/sotl/app2web/get_auth_token/?aid=1459&client_id=bda89680-037b-49f7-91a9-70c8226b8143&web_to_app_redirect_uri=https://app-va.tiktokv.com/redirect?decode_once=1" \
  -H "Cookie: tt_csrf_token=...; ttwid=..."

# Response (JSON)
# { "data": { "token": "...", "redirect_url": "..." } }
# Tip: Generate a QR code from "redirect_url"
```

#### Step 3: Poll for Status
Check if the user has scanned the QR code. Repeat every ~3 seconds.

```bash
# Request
# Note: "msToken" and "passport_csrf_token" come from Step 2's response cookies
curl -X POST "https://web-va.tiktok.com/passport/web/sotl/app2web/check_auth_token/?token=<TOKEN_FROM_STEP_2>&aid=1459&client_id=bda89680-037b-49f7-91a9-70c8226b8143&did=<RANDOM_NUMBER>" \
  -H "Cookie: tt_csrf_token=...; ttwid=...; msToken=...; passport_csrf_token=..." \
  -H "x-tt-passport-csrf-token: <PASSPORT_CSRF_TOKEN>" \
  -H "Content-Length: 0"

# Response
# { "data": { "status": "confirmed" } }
# IF CONFIRMED: The response Set-Cookie headers contain your valid "sessionid"!
```

---

### 📡 2. Data Fetching API

Fetch a user's **Likes** or **Reposts**. Requires `sessionid` from authentication.

**Endpoints:**
- **Likes**: `https://www.tiktok.com/api/favorite/item_list/`
- **Reposts**: `https://www.tiktok.com/api/repost/item_list/`

**Example Request:**

```bash
curl "https://www.tiktok.com/api/favorite/item_list/?aid=1988&count=30&cursor=0" \
  -H "Cookie: sessionid=<YOUR_SESSION_ID>" \
  -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)..."
```

**Response Structure:**
```json
{
  "itemList": [
    {
      "id": "733...",
      "desc": "Video caption...",
      "video": { "playAddr": "...", "cover": "..." },
      "author": { "uniqueId": "..." }
    }
  ],
  "cursor": "1707...",
  "hasMore": true
}
```

---

### 🎬 3. Video Download API (No Watermark)

Extract a clean MP4 URL from a video ID. No login required.

**Endpoint**: `https://api22-normal-c-alisg.tiktokv.com/aweme/v1/feed/`

**Critical:** You **MUST** use a specific mobile User-Agent, otherwise you will get 403 Forbidden or captchas.

**Example Request:**

```bash
curl "https://api22-normal-c-alisg.tiktokv.com/aweme/v1/feed/?aweme_id=<VIDEO_ID>&iid=7318518857994389254&device_id=7318517321748022790&channel=googleplay&app_name=musical_ly&version_code=300904&device_platform=android&device_type=ASUS_Z01QD&version=9" \
  -H "User-Agent: com.zhiliaoapp.musically/300904 (Linux; U; Android 10; en_US; ASUS_Z01QD; Build/QQ3A.200805.001; Cronet/TTNetVersion:05187fef 2024-02-27 QuicVersion:dd0cd5e6 2024-02-01)"
```

**Parsing the Response:**
1.  Navigate to `aweme_list[0].video.play_addr.url_list`
2.  Pick the URL that contains `byteicdn.com` or `tiktokcdn.com`.
3.  **Important:** Does the URL contain `/music/`? If yes, it's audio-only. Skip it.
4.  Standard MP4 URLs look like: `https://api-va.tiktokv.com/aweme/v1/play/?video_id=...`

---

## ⚠️ Known Limits

- **Rate Limiting**: Aggressive polling/fetching = strict IP bans.
- **Region Locking**: Some videos are geoblocked.
- **Cookie Expiry**: Sessions are persistent but not eternal.

---

## 📜 Legal
This project is for **educational and research purposes only**. It is not affiliated with ByteDance or TikTok.
