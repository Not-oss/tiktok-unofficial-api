import requests
import json
import sys

# User Agent for Feed API (must be mobile app UA)
FEED_API_UA = 'com.zhiliaoapp.musically/300904 (Linux; U; Android 10; en_US; ASUS_Z01QD; Build/QQ3A.200805.001; Cronet/TTNetVersion:05187fef 2024-02-27 QuicVersion:dd0cd5e6 2024-02-01)'

def resolve_video_url(video_id):
    print(f"Resolving video URL for ID: {video_id}...")
    
    # Try multiple servers if needed
    feed_servers = [
        'api22-normal-c-alisg.tiktokv.com',
        'api16-normal-c-useast1a.tiktokv.com',
        'api19-normal-c-useast1a.tiktokv.com',
    ]
    
    for server in feed_servers:
        url = f'https://{server}/aweme/v1/feed/'
        params = {
            'aweme_id': video_id,
            'iid': '7318518857994389254',
            'device_id': '7318517321748022790',
            'channel': 'googleplay',
            'app_name': 'musical_ly',
            'version_code': '300904',
            'device_platform': 'android',
            'device_type': 'ASUS_Z01QD',
            'version': '9'
        }
        
        headers = {
            'User-Agent': FEED_API_UA,
            'Accept': 'application/json',
        }
        
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
            if response.status_code != 200:
                print(f"Error {response.status_code} on {server}")
                continue
                
            data = response.json()
            
            if 'aweme_list' in data and len(data['aweme_list']) > 0:
                aweme = data['aweme_list'][0]
                
                # Check different sources for the best URL
                sources = []
                if 'video' in aweme:
                    if 'play_addr' in aweme['video']:
                        sources.append(aweme['video']['play_addr']['url_list'])
                    if 'download_addr' in aweme['video']:
                        sources.append(aweme['video']['download_addr']['url_list'])
                        
                for url_list in sources:
                    # Filter audio-only URLs
                    valid_urls = [u for u in url_list if '/music/' not in u and 'mime_type=audio' not in u]
                    
                    if valid_urls:
                        # Prefer certain CDNs
                        preferred = next((u for u in valid_urls if 'byteicdn.com' in u or 'tiktokcdn.com' in u), valid_urls[0])
                        print(f"Found URL: {preferred}")
                        return preferred
                        
        except Exception as e:
            print(f"Exception on {server}: {e}")
            
    return None

def download_video(url, filename):
    print(f"Downloading to {filename}...")
    headers = {
        'User-Agent': FEED_API_UA,
        'Referer': 'https://www.tiktok.com/',
    }
    
    try:
        with requests.get(url, headers=headers, stream=True) as r:
            r.raise_for_status()
            with open(filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print("Download complete!")
        return True
    except Exception as e:
        print(f"Download failed: {e}")
        return False

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python downloader.py <video_id>")
        # Example ID
        video_id = '7330806746962808097' 
    else:
        video_id = sys.argv[1]
        
    url = resolve_video_url(video_id)
    if url:
        download_video(url, f'{video_id}.mp4')
    else:
        print("Could not resolve video URL.")
