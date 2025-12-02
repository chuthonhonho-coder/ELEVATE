from flask import Flask

app = Flask(__name__)

@app.route('/')
def index():
    return "<h1>Xin chào, Bóng Rổ News!</h1>"

if __name__ == "__main__":
    app.run(debug=True)
