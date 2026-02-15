import requests
import json
import time

DESKTOP_UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36'

def load_session():
    try:
        with open('session.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print("Error: session.json not found. Run auth.py first.")
        return None

def fetch_videos(session_cookies, video_type='like', count=30):
    """
    Fetch liked or reposted videos.
    video_type: 'like' (favorites) or 'repost'
    """
    
    endpoint = '/api/repost/item_list/' if video_type == 'repost' else '/api/favorite/item_list/'
    url = f'https://www.tiktok.com{endpoint}'
    
    params = {
        'aid': '1988',
        'app_language': 'fr',
        'app_name': 'tiktok_web',
        'browser_language': 'fr-FR',
        'browser_name': 'Mozilla',
        'browser_online': 'true',
        'browser_platform': 'MacIntel',
        'channel': 'tiktok_web',
        'cookie_enabled': 'true',
        'count': str(count),
        'coverFormat': '2',
        'cursor': '0',
        'device_platform': 'web_pc',
        'focus_state': 'true',
        'from_page': 'user',
        'is_fullscreen': 'false',
        'is_page_visible': 'true',
        'language': 'fr',
        'os': 'mac',
        'priority_region': 'FR',
        'region': 'FR',
        'screen_height': '1080',
        'screen_width': '1920',
        'tz_name': 'Europe/Paris',
        'user_is_login': 'true',
    }
    
    # Add secUid if available in session (not strictly required but good practice)
    # real code would extract it from profile info
    
    headers = {
        'User-Agent': DESKTOP_UA,
        'Accept': 'application/json',
        'Referer': 'https://www.tiktok.com/',
    }
    
    print(f"Fetching {video_type}s...")
    response = requests.get(url, params=params, headers=headers, cookies=session_cookies)
    
    try:
        data = response.json()
    except:
        print("Failed to parse JSON response")
        return [], None, False
        
    if 'itemList' not in data:
        print(f"No videos found or error: {data.get('status_msg', 'Unknown error')}")
        return [], None, False
        
    videos = []
    for item in data['itemList']:
        video = {
            'id': item['id'],
            'desc': item['desc'],
            'author': item['author']['uniqueId'],
            'cover': item['video']['cover'],
            'playAddr': item['video']['playAddr']
        }
        videos.append(video)
        
    return videos, data.get('cursor'), data.get('hasMore')

if __name__ == '__main__':
    cookies = load_session()
    if cookies:
        # Fetch Likes
        likes, cursor, has_more = fetch_videos(cookies, 'like')
        print(f"\n--- Likes ({len(likes)}) ---")
        for v in likes[:5]:
            print(f"- {v['desc'][:50]}... (by {v['author']})")
            
        # Fetch Reposts
        reposts, _, _ = fetch_videos(cookies, 'repost')
        print(f"\n--- Reposts ({len(reposts)}) ---")
        for v in reposts[:5]:
            print(f"- {v['desc'][:50]}... (by {v['author']})")
