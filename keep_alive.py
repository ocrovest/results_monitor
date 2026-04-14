from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "Goonbot is Online!"

def run():
    # host='0.0.0.0' makes it accessible externally
    # port=8080 is common for free hosting tiers
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True # This ensures the thread dies when the main script stops
    t.start()
