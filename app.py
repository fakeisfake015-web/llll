from flask import Flask, request, render_template_string, redirect
import urllib.parse

app = Flask(__name__)

HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>URL Shortener - Challenge 24</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .url-box {
            background-color: #f9f9f9;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }
        input[type="text"] {
            width: 100%;
            padding: 12px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
            box-sizing: border-box;
        }
        button {
            background-color: #f5576c;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #e04758;
        }
        .link {
            color: #007bff;
            word-break: break-all;
        }
        .hint {
            background-color: #fff3cd;
            padding: 15px;
            border-left: 4px solid #ffc107;
            margin-top: 20px;
            color: #856404;
        }
        .info {
            background-color: #d1ecf1;
            padding: 15px;
            border-left: 4px solid #17a2b8;
            margin-top: 20px;
            color: #0c5460;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔗 Secure URL Shortener</h1>
        <p style="text-align: center;">Shorten your long URLs and share them easily!</p>
        
        <div class="url-box">
            <h3>Create Short URL</h3>
            <form method="POST" action="/shorten">
                <input type="text" name="url" placeholder="Enter URL to shorten (e.g., https://example.com)" required>
                <button type="submit">Shorten URL</button>
            </form>
        </div>
        
        {% if short_url %}
        <div class="url-box">
            <h3>✅ Success!</h3>
            <p>Your shortened URL:</p>
            <p class="link"><a href="{{ short_url }}" target="_blank">{{ short_url }}</a></p>
        </div>
        {% endif %}
        
        <div class="info">
            <h4>📋 Popular Links:</h4>
            <p><a href="/redirect?url=https://google.com">Google</a></p>
            <p><a href="/redirect?url=https://github.com">GitHub</a></p>
            <p><a href="/redirect?url=https://stackoverflow.com">Stack Overflow</a></p>
        </div>
        
        <div class="hint">
            <h4>💡 Hint:</h4>
            <p>The redirect functionality doesn't validate URLs properly. What if you could redirect to an internal endpoint?</p>
            <p>Try accessing: <code>/admin</code></p>
        </div>
    </div>
</body>
</html>
'''

ADMIN_HTML = '''
<!DOCTYPE html>
<html>
<head>
    <title>Admin Panel - Internal Only</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f0f0f0;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .admin-panel {
            background-color: #d4edda;
            padding: 20px;
            border-radius: 5px;
            border: 2px solid #28a745;
        }
        h1 {
            color: #28a745;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="admin-panel">
            <h1>🔐 Admin Panel</h1>
            <p><strong>Access Granted!</strong></p>
            <p>This page should only be accessible from localhost.</p>
            <h3>Flag:</h3>
            <p style="font-family: monospace; font-size: 18px; color: #007bff;">{{ flag }}</p>
        </div>
    </div>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/shorten', methods=['POST'])
def shorten():
    url = request.form.get('url', '')
    # Create a "shortened" URL (just redirects)
    short_url = f"/redirect?url={urllib.parse.quote(url)}"
    return render_template_string(HTML, short_url=short_url)

@app.route('/redirect')
def redirect_url():
    url = request.args.get('url', '')
    
    # Vulnerable: No validation of redirect URL
    # Allows open redirect and SSRF
    if url:
        return redirect(url)
    else:
        return "No URL specified", 400

@app.route('/admin')
def admin():
    # Check if request is from localhost
    # Can be bypassed via open redirect
    remote_addr = request.remote_addr
    
    # Weak check - can be bypassed
    if remote_addr in ['127.0.0.1', 'localhost', '::1']:
        with open('/flag.txt', 'r') as f:
            flag = f.read().strip()
        return render_template_string(ADMIN_HTML, flag=flag)
    else:
        # But the redirect endpoint doesn't enforce this!
        return "Access Denied: Admin panel only accessible from localhost", 403

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
