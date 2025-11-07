from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "healthy",
                "mode": "vercel-http-handler"
            }).encode())
        else:
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({
                "name": "InsightAgent Engine",
                "version": "0.1.0",
                "status": "running",
                "note": "Simplified serverless version. Full LangGraph engine available in Docker."
            }).encode())

    def do_POST(self):
        if self.path == '/analyze':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)

            try:
                data = json.loads(post_data.decode('utf-8'))
                insights = []

                for row in data.get('data', []):
                    roas = row.get('ROAS') or row.get('roas')
                    if roas:
                        if roas < 1:
                            insights.append({
                                "type": "pause",
                                "condition": f"ROAS below 1 (current: {roas:.2f})",
                                "recommendation": "Pause ad immediately. Not profitable.",
                                "priority": "high",
                                "metrics": {"roas": roas}
                            })
                        elif 1 <= roas <= 2:
                            insights.append({
                                "type": "test",
                                "condition": f"ROAS 1-2 (current: {roas:.2f})",
                                "recommendation": "Test 2-3 new hooks/thumbnails; rotate in new ad.",
                                "priority": "high",
                                "metrics": {"roas": roas}
                            })

                response = {
                    "insights": insights,
                    "summary": {"total_insights": len(insights)},
                    "metadata": {"mode": "serverless"}
                }

                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(response).encode())
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
        else:
            self.send_response(404)
            self.end_headers()
