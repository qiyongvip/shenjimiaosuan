#!/usr/bin/env python3
"""
神机妙算 — AI 八字命理推演
本地 Web 服务，无需注册，隐私安全
"""

import json
import os
import sys
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bazi_engine import calc_bazi
from analyze import analyze_bazi

PORT = 8765

HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#1c1917">
<title>神机妙算 · AI命理推演</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif;background:#1c1917;color:#e7e5e4;min-height:100vh}
.container{max-width:600px;margin:0 auto;padding:24px 16px}
header{text-align:center;padding:32px 0 16px}
header h1{font-size:28px;color:#f5f5f4;letter-spacing:4px}
header p{font-size:13px;color:#78716c;margin-top:8px}
.subtitle{text-align:center;color:#a8a29e;font-size:14px;line-height:1.8;margin-bottom:24px;padding:0 12px}
.form-card{background:#292524;border-radius:16px;padding:24px;margin-bottom:16px}
.form-card h2{font-size:16px;color:#d6d3d1;margin-bottom:20px;text-align:center}
.field{margin-bottom:18px}
.field label{display:block;font-size:13px;color:#a8a29e;margin-bottom:6px}
.field input,.field select{width:100%;padding:12px;background:#1c1917;border:1px solid #44403c;border-radius:10px;color:#f5f5f4;font-size:16px;outline:none}
.field input:focus,.field select:focus{border-color:#d97706}
.row{display:flex;gap:12px}
.row .field{flex:1}
.btn{width:100%;padding:14px;background:linear-gradient(135deg,#d97706,#b45309);border:none;border-radius:12px;color:#fff;font-size:17px;font-weight:600;cursor:pointer;letter-spacing:2px;margin-top:8px;transition:opacity .2s}
.btn:active{opacity:.8}
.btn:disabled{opacity:.5}
.result-card{background:#292524;border-radius:16px;padding:24px;margin-top:16px;display:none;line-height:1.9}
.result-card h2{font-size:18px;color:#d97706;margin-bottom:12px}
.result-card .bazi-row{display:flex;justify-content:space-around;text-align:center;margin:16px 0;padding:12px;background:#1c1917;border-radius:10px}
.result-card .pillar{text-align:center}
.result-card .pillar .label{font-size:12px;color:#78716c}
.result-card .pillar .ganzhi{font-size:24px;color:#f5f5f4;font-weight:bold;margin:4px 0}
.result-card .pillar .wuxing{font-size:12px;color:#d97706}
.analysis-box{margin-top:20px;white-space:pre-wrap;font-size:15px;color:#d6d3d1;line-height:2}
.loading{text-align:center;padding:40px;color:#a8a29e;display:none}
.loading .spinner{display:inline-block;width:32px;height:32px;border:3px solid #44403c;border-top-color:#d97706;border-radius:50%;animation:spin 1s linear infinite;margin-bottom:12px}
@keyframes spin{to{transform:rotate(360deg)}}
.footer{text-align:center;font-size:12px;color:#57534e;padding:32px 0}
.disclaimer{font-size:12px;color:#57534e;text-align:center;margin-top:12px}
</style>
</head>
<body>
<div class="container">
<header>
  <h1>🪷 神机妙算</h1>
  <p>AI 八字命理推演</p>
</header>

<p class="subtitle">观天之道，执天之行。<br>输入生辰，照见因果。</p>

<div class="form-card">
  <h2>请输入生辰信息</h2>
  <div class="field">
    <label>出生日期（公历）</label>
    <input type="date" id="birthDate" value="1990-01-01">
  </div>
  <div class="field">
    <label>出生时间</label>
    <input type="time" id="birthTime" value="12:00">
  </div>
  <div class="row">
    <div class="field">
      <label>出生地点</label>
      <input type="text" id="birthPlace" placeholder="例如：江苏南通" value="江苏南通">
    </div>
    <div class="field">
      <label>性别</label>
      <select id="gender">
        <option value="男">男 · 乾造</option>
        <option value="女">女 · 坤造</option>
      </select>
    </div>
  </div>
  <button class="btn" onclick="doAnalyze()">🔮 开始推演</button>
  <p class="disclaimer">无需注册 · 无数据留存 · 仅供娱乐</p>
</div>

<div class="loading" id="loading">
  <div class="spinner"></div>
  <p>天机推演中，请稍候...</p>
</div>

<div class="result-card" id="result">
  <h2 id="resultTitle"></h2>
  <div class="bazi-row" id="baziDisplay"></div>
  <div class="analysis-box" id="analysisBox"></div>
</div>

<div class="footer">Powered by Ollama · 本地运行，隐私安全</div>
</div>

<script>
async function doAnalyze(){
  const btn=document.querySelector('.btn');
  const loading=document.getElementById('loading');
  const result=document.getElementById('result');
  
  btn.disabled=true;
  loading.style.display='block';
  result.style.display='none';
  
  const data={
    date: document.getElementById('birthDate').value,
    time: document.getElementById('birthTime').value,
    place: document.getElementById('birthPlace').value,
    gender: document.getElementById('gender').value
  };

  try{
    const resp=await fetch('/api/analyze',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify(data)
    });
    const json=await resp.json();
    
    document.getElementById('resultTitle').textContent=
      json.gender+' · '+json.date+' · '+json.place+' · 属'+json.bazi.shengxiao;
    
    const pillars=json.bazi.ganzhi;
    document.getElementById('baziDisplay').innerHTML=
      ['年柱','月柱','日柱','时柱'].map((k,i)=>`<div class="pillar"><div class="label">${k}</div><div class="ganzhi">${pillars[i]}</div><div class="wuxing">${json.bazi.tiangan[i]}${json.bazi.dizhi[i]}</div></div>`).join('');
    
    document.getElementById('analysisBox').textContent=json.analysis;
    result.style.display='block';
  }catch(e){
    alert('推演失败: '+e.message);
  }finally{
    btn.disabled=false;
    loading.style.display='none';
  }
}
</script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._serve_html()
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/api/analyze":
            self._handle_analyze()
        elif self.path == "/api/bazi":
            self._handle_bazi()
        else:
            self.send_error(404)

    def _serve_html(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def _handle_bazi(self):
        """仅计算八字，不做 AI 解读（快速）"""
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            dt = datetime.strptime(f"{body['date']} {body['time']}", "%Y-%m-%d %H:%M")
            bazi = calc_bazi(dt)
            self._json_response({
                "bazi": bazi,
                "gender": body.get("gender", "男"),
                "place": body.get("place", ""),
            })
        except Exception as e:
            self._json_error(str(e))

    def _handle_analyze(self):
        """完整分析：计算八字 + AI 解读"""
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            dt = datetime.strptime(f"{body['date']} {body['time']}", "%Y-%m-%d %H:%M")
            gender = body.get("gender", "男")
            place = body.get("place", "")

            # 计算八字
            bazi = calc_bazi(dt)

            # AI 解读
            analysis = analyze_bazi(dt, gender)

            self._json_response({
                "date": body["date"],
                "time": body["time"],
                "gender": gender,
                "place": place,
                "bazi": {
                    "shengxiao": bazi["生肖"],
                    "ganzhi": [
                        bazi["八字"]["年柱"],
                        bazi["八字"]["月柱"],
                        bazi["八字"]["日柱"],
                        bazi["八字"]["时柱"],
                    ],
                    "tiangan": bazi["天干"],
                    "dizhi": bazi["地支"],
                    "rishu": bazi["日主"],
                    "rishu_wuxing": bazi["日主五行"],
                    "nayin": bazi["纳音"],
                    "shishen": bazi["十神"],
                },
                "analysis": analysis,
            })
        except Exception as e:
            self._json_error(str(e))

    def _json_response(self, data):
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def _json_error(self, msg):
        self.send_response(500)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(json.dumps({"error": msg}, ensure_ascii=False).encode("utf-8"))

    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]}")


def main():
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    print(f"""
╔══════════════════════════════════╗
║     🪷 神机妙算 · AI 命理推演    ║
║                                  ║
║  本地运行: http://localhost:{PORT}  ║
║  手机访问: http://<你的IP>:{PORT}   ║
║                                  ║
║  Ctrl+C 停止服务                 ║
╚══════════════════════════════════╝
""")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 再见")


if __name__ == "__main__":
    main()
