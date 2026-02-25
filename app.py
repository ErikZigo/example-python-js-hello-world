from flask import Flask
import os
app = Flask(__name__)
@app.route("/", methods=["GET", "POST"])
def index():
    return """
    <html>
      <body style="font-family: sans-serif; padding: 2rem;">
        <h1>Hello from Keboola!</h1>
        <p>Your Python/JS Data App is running.</p>
      </body>
    </html>
    """
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
