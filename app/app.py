"""A fictional checkout service exposing one synthetic signal."""
from http.server import BaseHTTPRequestHandler, HTTPServer

error_active = 0


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, media_type="text/plain; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            return self.respond(200, "healthy\n")
        if self.path == "/metrics":
            return self.respond(
                200,
                "# HELP demo_checkout_error_active Whether the synthetic error is active.\n"
                "# TYPE demo_checkout_error_active gauge\n"
                f'demo_checkout_error_active{{component="checkout-api"}} {error_active}\n',
                "text/plain; version=0.0.4; charset=utf-8",
            )
        return self.respond(404, "not found\n")

    def do_POST(self):
        global error_active
        if self.path == "/simulate/error":
            error_active = 1
            return self.respond(200, "synthetic error enabled\n")
        if self.path == "/simulate/clear":
            error_active = 0
            return self.respond(200, "synthetic error cleared\n")
        return self.respond(404, "not found\n")


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
