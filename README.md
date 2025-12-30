# YouTube Digest
### Video Demo: <https://youtu.be/clTokWNrW9Y>
**Contributors:** faithmod

## Description:
This app was made to show users all new videos in their subscription feed in a simple digest email.

Users have to configure their app using a flask server, then schedule the `emailer.py` program to run according to their schedule.

The app is able to store priority channels and display videos from them first in the email, and displays videos with links to the content itself and the content creators' channels.

Configuration can be altered at any time by running `app.py`, and should handle most errors. If anything does go wrong, errors will be flashed on the screen when running `app.py`.

Three additional files will be generated when using this app:
- `videos.db`
	- A SQLite database that holds all sent videos
- `token.pickle`
	- A file that stores your API login details
- `settings.json`
	- A JSON file that stores your email settings

Users will need to alter the `email.env` file for the app to be functional.

# Installation Guide
## Prerequisites
### Create your own YouTube API project
Whilst I would love to make use of my own API project for everyone, there are not enough units to go around unfortunately. Until this becomes an actual app, you'll have to create your own API project using Google's 'YouTube Data API v3' library.

The guide below sets up your app, and creates a JSON file storing your client secret details. Keep this file safe and be sure to rename it as below.

**Follow the following steps to get started:**
1) Go to <https://console.cloud.google.com>
2) Click 'Select a project' and create a new project from there (I would name it YouTube Digest, but you can name it whatever you like)
3) Head over to the left sidebar and click 'APIs & Services', then search for and enable 'YouTube Data API v3'
4) Under the 'APIs & Services' menu, click on 'OAuth consent screen'
5) Fill in your app details, but be sure to select the 'External' user option 
6) Under the 'Audience' tab, add yourself (and anyone else you would like to have access) as a test user
7) Return to the 'APIs & Services' menu, and select 'Credentials'
8) Click on 'Create credentials' and select 'OAuth client ID'
9) Choose 'Desktop app' in the dropdown menu and click 'Create'
10) Download your client secret JSON file and rename it to `client_secret.json`

### Setup your App Password for Gmail
For this program to send emails on your behalf, it'll have to login to your Gmail account to do so (sorry - there is only support for Gmail at this time). Instead of using your actual account password, we'll use an 'App password' that you can generate by following the below:

**Follow the following steps to get started:**
1) Go to https://myaccount.google.com/security and make sure 2-step verification is on
2) Search for 'App passwords' in the search bar, then click on this option
3) After signing in, create a new app password called 'YouTube Digest' (or anything really)
4) Copy and paste this password after `EMAIL_PASSWORD=` in the `email.env` file in the project folder
5) Enter your email address after `EMAIL_ADDRESS=` in that same file, and save it (make sure no one else has access to this file path, or they could also send emails on your behalf!)

## Configure the app
Once you've completed the above, run `python app.py` from the terminal. This will start a local server (using Flask) that is accessible from http://localhost:5000. 

Once the webpage has loaded, you'll see a webpage where you can configure the following settings:
- Sender name
	- The sender name that will be displayed in the email (default value is YouTube digest)
- Recipient email
	- The email that will receive the digest - must be filled in (no default value)
- Time window
	- How far back in time videos will be fetched from (default value is 24)
- Priority channels
	- Lists all the channels you're subscribed to so you can highlight the channels you want to see first (no default value)
- Max activities per channel
	- The maximum number of activities that can be sent from each of the channels you're subscribed to - activities include video uploads, but also include objects such as playlist uploads (default value is 50)

You **MUST** add a recipient email, otherwise the program won't run.

When done configuring your settings, click 'Save Settings' to save!

## Send your first email
You can send emails directly from this webpage if you wish! Just be aware that videos will not be sent twice, so you'll have to wait until your specified time window has passed before you can see new videos!

Be patient when generating emails - it usually takes just under a minute for the app to fetch your information.

### Scheduling the app
To make the most out of this app, you should schedule it to run using your OS scheduler - for example, use Task Scheduler if on Windows.

# Additional info
## API Limits
You have 10,000 units per day available for any YouTube API project you make by default. The app makes a few requests that take up certain units, namely:
- Subscription requests
	- These code 1 unit each
	- The app will run 1 unit each 50 pages of subscriptions (so 145 subscriptions = 3 units)
	- The app runs this to get a list of your subscriptions on the settings page and will rerun the request when the page is refreshed (will be optimised later)
	- The app also returns a full request of subscriptions once when you send an email
- Activity requests
	- These cost 1 unit each
	- The app will run 1 unit each 50 pages of activities (which is why the max is set to 50 for now - hopefully channels are not uploading more than ~25 videos in your timeframe)
	- The app runs this for each subscription to collect uploaded videos (so 145 subscriptions = 145 units)

Thus, if you have 145 subscriptions and ran the app after configuring settings and sending an email, you would've used ~160 units!