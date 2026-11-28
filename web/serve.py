#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在本机 127.0.0.1:8777 启动一个静态服务器并打开浏览器，用于运行网页版。"""
import http.server
import os
import socketserver
import threading
import webbrowser

PORT = 8777
BASE = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".wasm": "application/wasm",
        ".swf": "application/x-shockwave-flash",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE, **kwargs)

    def log_message(self, fmt, *args):
        print("[server] " + fmt % args)


def main():
    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        url = "http://127.0.0.1:%d/" % PORT
        print("Battle Panic 修改版：%s" % url)
        print("按 Ctrl+C 结束。")
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
        httpd.serve_forever()


if __name__ == "__main__":
    main()
