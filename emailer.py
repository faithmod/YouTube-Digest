import os
import sqlite3
from datetime import datetime, timedelta, timezone
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
from helpers import send_email, format_email_html, init_database, load_settings, validator

SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']

settings = load_settings()

def authenticate_youtube():
    # logs you into YouTube's API
    API_SERVICE_NAME = "youtube"
    API_VERSION = "v3"
    creds = None
    
    # check if logged in before
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token) # oh look, it's pickle (you can serialise and deserialise for ease) rick!
    
    # if not logged in or expired, log in now
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('client_secret.json', SCOPES)
            creds = flow.run_local_server(port=0) # 0 means use any available port!
        
        # save login for next time
        with open('token.pickle', 'wb') as token: # wb = write binary
            pickle.dump(creds, token)
    
    return build(API_SERVICE_NAME, API_VERSION, credentials=creds) # returns what we'll be referring to as 'youtube' from now on

def get_subscribed_channels(youtube):
    # gets all channels you're subscribed to - collecting channel id, channel title, and channel profile picture
    channels = [] # will store all channel data!
    request = youtube.subscriptions().list(part="snippet", mine=True, maxResults=50) # have to specify max as 50 otherwise more requests will be made (50 is max before next page methinks)
    
    while request: # runs until request is false (so no more pages are found)
        response = request.execute()
        for item in response['items']:
            channels.append({
                'id': item['snippet']['resourceId']['channelId'],
                'title': item['snippet']['title'],
                'pfp': item['snippet']['thumbnails']['medium']['url']
            })
        request = youtube.subscriptions().list_next(request, response) # next page!
    return channels

def get_recent_subscription_videos(youtube, channels, hours=24, max=50):
    # gets recent videos from subscriptions
    videos = [] # all the videos we catch will be stored here!
    published_after = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat() # how far in the past we go; default is 1 day

    for channel in channels:
        try:
            # get activities from each subscription feed
            request = youtube.activities().list(
                part = "snippet,contentDetails",
                channelId = channel['id'],
                publishedAfter = published_after,
                maxResults = max
            )
            response = request.execute()

            # process each activity in list - not all of them are videos!
            for item in response['items']:
                # only collect new videos
                if item['snippet']['type'] == 'upload':
                    print(f"Video found: {item['snippet']['title']}")
                    videos.append({
                        'id': item['contentDetails']['upload']['videoId'],
                        'channel_id': channel['id'],
                        'title': item['snippet']['title'],
                        'channel': item['snippet']['channelTitle'],
                        'v_thumbnail': item['snippet']['thumbnails']['medium']['url'],
                        'c_thumbnail': channel['pfp'],
                        'published': item['snippet']['publishedAt'],
                        'priority': (1 if channel['id'] in settings.get('priority_channels', []) else 0) # returns '[]' just in case it does not exist
                    })
        except Exception as e:
            print(f"Error getting subscription activities for {channel['title']}: {e}")
    return videos

def filter_new_videos(videos):
    # skips videos that have already been sent
    conn = sqlite3.connect('videos.db')
    cursor = conn.cursor()
    
    priority_videos = []
    other_videos = []
    for video in videos:
        cursor.execute("SELECT id FROM videos WHERE id = ?", (video['id'],))
        if not cursor.fetchone():  # video not in database = new video
            if video['priority'] == 1: # makes sure priority videos appear first
                priority_videos.append(video)
            else:
                other_videos.append(video)
    
    conn.close()

    new_videos = priority_videos + other_videos
    return new_videos

def mark_videos_sent(videos):
    # marks videos as sent 
    conn = sqlite3.connect('videos.db')
    cursor = conn.cursor()
    
    for video in videos:
        cursor.execute(
            "INSERT INTO videos (id, channel_id, title, channel, published, priority, sent_date) VALUES (?, ?, ?, ?, ?, ?, ?)", (
                video['id'],
                video['channel_id'],
                video['title'],
                video['channel'],
                video['published'],
                video['priority'],
                datetime.now().isoformat())
        )
    
    conn.commit()
    conn.close()

def main():
    # check anything can even be run!
    recipient_email = validator()

    # set up database
    init_database()
    
    # log into YouTube
    print("Logging into YouTube...")
    youtube = authenticate_youtube()
    
    # get recent from subscriptions
    print("Getting your subscriptions...")
    channels = get_subscribed_channels(youtube)
    print(f"Found {len(channels)} channels")

    # get recent videos from subscriptions
    print("Getting recent videos from your subscriptions...\n")
    all_videos = get_recent_subscription_videos(youtube, channels, hours=24) #default is 24, but you can pass in different numbers
    print(f"\nFound {len(all_videos)} videos")

    # filter out ones we already sent
    new_videos = filter_new_videos(all_videos)
    print(f"Found {len(new_videos)} new videos")

    email_html = format_email_html(new_videos)
    send_email(f"YouTube Digest - {len(new_videos)} new videos", recipient_email, email_html)
    mark_videos_sent(new_videos)
    print("\nEmail sent!")

if __name__ == "__main__":
    main()