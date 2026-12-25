"""本地 HTTP 服务器，用于在手机上访问编辑器."""
import http.server
import socketserver
import webbrowser
import pathlib

PORT = 8000
Handler = http.server.SimpleHTTPRequestHandler

def main():
    # 切换到脚本所在目录
    script_dir = pathlib.Path(__file__).resolve().parent
    import os
    os.chdir(script_dir)

    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        url = f"http://localhost:{PORT}/"
        print(f"本地服务器已启动: {url}")
        print(f"手机请访问: http://{socket.gethostname()}:{PORT}/")
        print("按 Ctrl+C 停止服务器")
        webbrowser.open(url)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务器已停止")

if __name__ == "__main__":
    main()
