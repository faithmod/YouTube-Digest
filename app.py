from flask import Flask, render_template, request, redirect, flash
from helpers import load_settings, save_settings
from emailer import authenticate_youtube, get_subscribed_channels, main
import os

app = Flask(__name__)
app.secret_key = os.urandom(24)  # random cookie used to store (encrypted) flash messages

@app.route('/')
def index():
    # main page - hosts settings and allows you to send an email directly
    settings = load_settings()

    # fetch user's subscribed channels
    try:
        youtube = authenticate_youtube()
        channels = get_subscribed_channels(youtube)
        # sort alphabetically for easier selection - lambda creates and destroys function x to sort by title
        channels = sorted(channels, key=lambda x: x['title'].lower())
    except Exception as e:
        print(f"Error fetching channels: {e}")
        channels = []
        flash('Could not load channels. Please authenticate first.', 'error')
    
    return render_template('index.html', settings=settings, channels=channels)

@app.route('/save', methods=['POST'])
def save():
    # saves your form settings!
    try:
        settings = {
            'sender_name': request.form.get("sender_name"),
            'recipient_email': request.form.get("recipient_email", 24),
            'hours': int(request.form.get('hours')),
            'priority_channels': request.form.getlist('priority_channels'),
            'max_results_per_channel': int(request.form.get('max_results_per_channel', 50))
        }
        save_settings(settings)
        flash("Settings saved successfully!", 'success')

    except Exception as e:
        flash(f"Error saving settings: {e}", 'error')

    return redirect("/")

@app.route('/email', methods=['POST'])
def email():
    # sends an email directly!
    try:
        main()
        flash("Email sent successfully!", 'success')

    except Exception as e:
        flash(f"Error sending email: {e}", 'error')

    return redirect("/")

if __name__ == '__main__':
    print("\n" + "="*50)
    print("YouTube Digest Configuration Server")
    print("="*50)
    print("\nYou're running this from the terminal? BORING!")
    print("I guess you have no other option (for now)...")
    print("\nOpen your browser and go to: http://localhost:5000")
    print("Press CTRL+C to stop the server (but you knew that, anyway ;) )\n")
    app.run(debug=False, port=5000) # set to debug=False when done!