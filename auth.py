import requests
import time
import json
import qrcode
import sys

# User Agents
MOBILE_UA = 'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Mobile Safari/537.36'

# API Constants
CLIENT_ID = 'bda89680-037b-49f7-91a9-70c8226b8143'
AID = '1459'
REDIRECT_URI = 'https://app-va.tiktokv.com/redirect?decode_once=1'
FALLBACK_URI = 'https://www.tiktok.com/login?enter_from=personal_homepage&enter_method=enter_personal_homepage&lang=fr&launch_type=0&redirect_url=https%3A%2F%2Fwww.tiktok.com%2Fprofile%3Flang%3Dfr&tt_not_installed=true'

SYNC_SERVERS = [
    'login-no1a.www.tiktok.com',
    'web-va.tiktok.com',
    'us.tiktok.com',
]

def get_initial_cookies():
    print("[AUTH-1] Getting initial cookies...")
    url = 'https://www.tiktok.com/login/?enter_method=enter_personal_homepage&enter_from=personal_homepage&launch_type=0&lang=en'
    headers = {
        'User-Agent': MOBILE_UA,
        'Accept': 'text/html,application/xhtml+xml',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '"Android"',
    }
    
    session = requests.Session()
    session.get(url, headers=headers)
    
    cookies = session.cookies.get_dict()
    print(f"[AUTH-1] Got cookies: {list(cookies.keys())}")
    return session

def get_auth_token(session):
    print("[AUTH-2] Getting auth token...")
    url = 'https://www.tiktok.com/passport/web/sotl/app2web/get_auth_token/'
    params = {
        'aid': AID,
        'web_to_app_redirect_uri': REDIRECT_URI,
        'web_to_app_fallback_uri': FALLBACK_URI,
        'client_id': CLIENT_ID
    }
    headers = {
        'User-Agent': MOBILE_UA,
        'Accept': 'application/json, text/javascript',
        'Referer': 'https://www.tiktok.com/login/',
        'sec-ch-ua-mobile': '?1',
        'sec-ch-ua-platform': '"Android"',
    }
    
    response = session.get(url, params=params, headers=headers)
    data = response.json()
    
    if data['message'] != 'success':
        print(f"Error: {data['message']}")
        sys.exit(1)
        
    token = data['data']['token']
    redirect_url = data['data']['redirect_url']
    
    # Store cookies from response (msToken, passport_csrf_token)
    session.cookies.update(response.cookies)
    
    print(f"[AUTH-2] Got auth token: {token}")
    
    # Get short URL (optional but cleaner)
    try:
        shorten_resp = session.post('https://www.tiktok.com/shorten/?aid=1988', 
            data={'targets': redirect_url, 'belong': 'tiktok-webapp-qrcode'},
            headers={'User-Agent': MOBILE_UA})
        short_url = shorten_resp.json()['data'][0]['short_url']
        print(f"[AUTH-3] Scan this URL: {short_url}")
        
        # Display QR Code in terminal
        qr = qrcode.QRCode()
        qr.add_data(short_url)
        qr.print_ascii(invert=True)
    except:
        print(f"[AUTH-3] Scan this URL: {redirect_url}")
        
    return token

def poll_for_auth(session, token):
    print("[AUTH-4] Polling for confirmation (scan the QR code now!)...")
    
    # Generate random DID
    import random
    did = str(random.randint(1000000000000000000, 9999999999999999999))
    
    poll_count = 0
    while True:
        poll_count += 1
        server = SYNC_SERVERS[(poll_count - 1) % len(SYNC_SERVERS)]
        
        url = f'https://{server}/passport/web/sotl/app2web/check_auth_token/'
        params = {
            'token': token,
            'aid': AID,
            'client_id': CLIENT_ID,
            'sdk_version': '2.1.11-tiktokbeta.3',
            'account_sdk_source': 'web',
            'multi_login': '1',
            'did': did
        }
        
        # Important: pass msToken if present
        ms_token = session.cookies.get('msToken')
        if ms_token:
            params['msToken'] = ms_token
            
        headers = {
            'User-Agent': MOBILE_UA,
            'Accept': 'application/json',
            'Content-Length': '0', # Empty body
            'x-tt-passport-csrf-token': session.cookies.get('passport_csrf_token', ''),
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"',
        }
        
        try:
            response = session.post(url, params=params, headers=headers, data='')
            
            # Update msToken if changed
            if 'msToken' in response.cookies:
                session.cookies.update(response.cookies)
                
            if response.status_code == 503:
                print(f"[POLL][{server}] 503 Service Unavailable, retrying...")
                time.sleep(3)
                continue
                
            # Handle non-JSON response gracefully
            try:
                data = response.json()
            except ValueError:
                print(f"[POLL][{server}] Invalid JSON response, retrying...")
                time.sleep(3)
                continue

            status = data.get('data', {}).get('status')
            
            if status == 'confirmed':
                print(f"\n[AUTH-5] SUCCESS! Confirmed.")
                session.cookies.update(response.cookies)
                return session.cookies.get_dict()
                
            elif status == 'scanned':
                print(f"[POLL][{server}] Scanned! Waiting for confirmation on phone...", end='\r')
            elif status == 'expired':
                print(f"\n[POLL][{server}] QR Code expired.")
                sys.exit(1)
            elif status == 'new':
                print(f"[POLL][{server}] Waiting for scan... (poll #{poll_count})", end='\r')
            else:
                print(f"\n[POLL][{server}] Unknown status: {status}")
                
        except Exception as e:
            print(f"\n[POLL][{server}] Error: {e}")
            
        time.sleep(3)

if __name__ == '__main__':
    session = get_initial_cookies()
    token = get_auth_token(session)
    final_cookies = poll_for_auth(session, token)
    
    with open('session.json', 'w') as f:
        json.dump(final_cookies, f, indent=2)
        
    print(f"\n[DONE] Session cookies saved to session.json")
    print(f"Session ID: {final_cookies.get('sessionid', 'NOT FOUND')}")
