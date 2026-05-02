from flask import Flask, request, jsonify, render_template_string
import requests
import time

app = Flask(__name__)

# ---------- embedded template ----------
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>RIZERxGHOST</title>
<style>
  :root {
    --bg: #0a0a0a;
    --card: #111;
    --accent: #e60073;
    --accent2: #00e6e6;
    --text: #ddd;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Segoe UI', 'Orbitron', sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 100vh;
    padding: 20px;
    background-image: radial-gradient(circle at 20% 30%, rgba(230,0,115,0.08) 0%, transparent 50%),
                      radial-gradient(circle at 80% 70%, rgba(0,230,230,0.08) 0%, transparent 50%);
  }
  .brand {
    font-size: 3rem;
    font-weight: 900;
    letter-spacing: 5px;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 10px;
    text-shadow: 0 0 30px rgba(230,0,115,0.5);
  }
  .card {
    background: var(--card);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 20px;
    padding: 35px 30px;
    width: 100%;
    max-width: 450px;
    backdrop-filter: blur(20px);
    box-shadow: 0 20px 60px rgba(0,0,0,0.8), 0 0 40px rgba(230,0,115,0.15);
  }
  .input-group {
    margin-bottom: 20px;
  }
  label {
    display: block;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-bottom: 6px;
    color: var(--accent2);
  }
  select, input {
    width: 100%;
    padding: 14px 18px;
    background: #1a1a1a;
    border: 1px solid #2a2a2a;
    border-radius: 12px;
    color: #fff;
    font-size: 1rem;
    outline: none;
    transition: 0.2s;
    font-family: inherit;
  }
  select:focus, input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 15px rgba(230,0,115,0.4);
  }
  button {
    width: 100%;
    padding: 16px;
    background: linear-gradient(135deg, var(--accent), #b0005a);
    color: white;
    border: none;
    border-radius: 12px;
    font-size: 1.1rem;
    font-weight: bold;
    letter-spacing: 2px;
    cursor: pointer;
    transition: 0.3s;
    text-transform: uppercase;
    margin-top: 10px;
    position: relative;
    overflow: hidden;
  }
  button:hover {
    transform: scale(1.02);
    box-shadow: 0 0 30px var(--accent);
  }
  button:disabled {
    opacity: 0.5;
    transform: none;
    box-shadow: none;
    cursor: wait;
  }
  .result-box {
    margin-top: 25px;
    padding: 20px;
    background: #0f0f0f;
    border-radius: 12px;
    border: 1px solid #2a2a2a;
    word-break: break-all;
    font-family: monospace;
    font-size: 0.95rem;
    color: #b0b0b0;
    white-space: pre-wrap;
    min-height: 80px;
    transition: 0.2s;
  }
  .result-box.error {
    border-color: #ff4d4d;
    color: #ff8080;
  }
  .footer {
    margin-top: 40px;
    display: flex;
    flex-wrap: wrap;
    gap: 15px;
    justify-content: center;
  }
  .footer a {
    color: #888;
    text-decoration: none;
    font-size: 0.9rem;
    padding: 8px 15px;
    border: 1px solid #222;
    border-radius: 30px;
    transition: 0.2s;
    background: rgba(255,255,255,0.02);
  }
  .footer a:hover {
    color: white;
    border-color: var(--accent);
    box-shadow: 0 0 12px rgba(230,0,115,0.3);
  }
  .loading-spinner {
    display: inline-block;
    width: 18px;
    height: 18px;
    border: 2px solid rgba(255,255,255,0.3);
    border-top: 2px solid white;
    border-radius: 50%;
    animation: spin 0.6s linear infinite;
    margin-right: 8px;
    vertical-align: middle;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
  <div class="brand">RIZERxGHOST</div>
  <div class="card">
    <div class="input-group">
      <label>Region</label>
      <select id="region">
        <option value="bd">🇧🇩 Bangladesh (BD)</option>
        <option value="ind">🇮🇳 India</option>
      </select>
    </div>
    <div class="input-group">
      <label>Team Code</label>
      <input type="text" id="teamcode" placeholder="Enter team code" autocomplete="off">
    </div>
    <div class="input-group">
      <label>Ghost Name</label>
      <input type="text" id="ghostname" placeholder="Enter ghost name" autocomplete="off">
    </div>
    <button id="sendBtn" onclick="sendRequest()">⚡ SEND REQUEST</button>
    <div id="result" class="result-box" style="display:none;"></div>
  </div>
  <div class="footer">
    <a href="https://t.me/rizerxbackup" target="_blank">📢 Backup Channel</a>
    <a href="https://t.me/rizerxupdate" target="_blank">🔄 Updates</a>
    <a href="https://t.me/beotherjkman" target="_blank">💬 Telegram</a>
    <a href="https://youtube.com/@darkdevil14890" target="_blank">▶️ YouTube</a>
    <a href="https://tiktok.com/@darkdevil148990" target="_blank">🎵 TikTok</a>
  </div>
  <script>
    async function sendRequest() {
      const region = document.getElementById('region').value;
      const teamcode = document.getElementById('teamcode').value.trim();
      const ghostname = document.getElementById('ghostname').value.trim();
      const resultBox = document.getElementById('result');
      const btn = document.getElementById('sendBtn');

      if (!teamcode || !ghostname) {
        resultBox.style.display = 'block';
        resultBox.className = 'result-box error';
        resultBox.textContent = '❗ Please fill both Team Code and Ghost Name.';
        return;
      }

      // Show loading state
      btn.disabled = true;
      btn.innerHTML = '<span class="loading-spinner"></span> SENDING...';
      resultBox.style.display = 'block';
      resultBox.className = 'result-box';
      resultBox.textContent = '🚀 SENDING GHOST...';

      const start = performance.now();
      try {
        const response = await fetch(`/api?region=${region}&teamcode=${encodeURIComponent(teamcode)}&ghostname=${encodeURIComponent(ghostname)}`);
        const data = await response.text();
        const elapsed = (performance.now() - start).toFixed(0);

        if (!response.ok) {
          resultBox.className = 'result-box error';
          resultBox.textContent = `❌ Error ${response.status}: ${data || 'Unknown error'} (took ${elapsed}ms)`;
        } else {
          resultBox.className = 'result-box';
          resultBox.textContent = data + `\n\n⏱ Response time: ${elapsed}ms`;
        }
      } catch (err) {
        resultBox.className = 'result-box error';
        resultBox.textContent = '⛔ Network error: ' + err.message;
      } finally {
        btn.disabled = false;
        btn.innerHTML = '⚡ SEND REQUEST';
      }
    }

    // Allow pressing Enter to submit
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && document.activeElement.tagName !== 'BUTTON') {
        sendRequest();
      }
    });
  </script>
</body>
</html>
'''

# ---------- Flask routes ----------
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api')
def proxy_api():
    region = request.args.get('region', 'bd').lower()
    teamcode = request.args.get('teamcode', '').strip()
    ghostname = request.args.get('ghostname', '').strip()

    if not teamcode or not ghostname:
        return jsonify({"error": "teamcode and ghostname are required"}), 400

    # Build external URL
    if region == 'bd':
        url = f"https://rizerxghostbd.onrender.com/x/{teamcode}/{ghostname}"
    else:
        url = f"https://rizerxghostind.onrender.com/x/{teamcode}/{ghostname}"

    try:
        # Fast request, timeout 3s to guarantee under 1s most of the time
        resp = requests.get(url, timeout=3, headers={'User-Agent': 'RIZERxGHOST-Proxy/1.0'})
        # Return exactly what the API returned
        return resp.text, resp.status_code, {'Content-Type': resp.headers.get('Content-Type', 'text/plain')}
    except requests.exceptions.Timeout:
        return "Request timed out (3s)", 504
    except Exception as e:
        return f"Proxy error: {str(e)}", 502

# ---------- Vercel serverless entrypoint ----------
# (No app.run() needed on Vercel)
if __name__ == '__main__':
    app.run(debug=True)