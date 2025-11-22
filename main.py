import mimetypes
import pathlib
import urllib.parse
import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from jinja2 import Environment, FileSystemLoader, Template

from src.utils.logger import logger

env = Environment(loader=FileSystemLoader("./src"))
template = env.get_template("/read_template.html")


class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)
        if pr_url.path == "/":
            self.send_html("src/index.html")
        elif pr_url.path == "/message":
            self.send_html("src/message.html")
        elif pr_url.path == "/read":
            self.read_data()
            self.send_html("src/read.html")
        else:
            if pathlib.Path().joinpath(pr_url.path[1:]).exists():
                self.send_static()
            else:
                self.send_html("src/error.html", 404)

    def do_POST(self):
        data = self.rfile.read(int(self.headers["Content-Length"]))
        data_parse = urllib.parse.unquote_plus(data.decode())
        data_dict = {
            key: value for key, value in [el.split("=") for el in data_parse.split("&")]
        }
        self.save_data(data_dict)
        print(data_dict)
        self.send_response(302)
        self.send_header("Location", "/")
        self.end_headers()

    def send_html(self, filename, status=200):
        self.send_response(status)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        with open(filename, "rb") as file:
            self.wfile.write(file.read())

    def send_static(self):
        self.send_response(200)
        mt = mimetypes.guess_type(self.path)
        if mt:
            print(str(mt[0]))
            self.send_header("Content-type", str(mt[0]))
        else:
            self.send_header("Content-type", "text/plain")
        self.end_headers()
        with open(f".{self.path}", "rb") as file:
            self.wfile.write(file.read())

    def save_data(self, new_data):
        if new_data["username"] == "" and new_data["message"] == "":
            return
        data_storage_path = "./storage/data.json"
        data = {}
        try:
            with open(data_storage_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError) as err:
            logger.error(err)

        data[str(datetime.now())] = new_data

        try:
            with open(data_storage_path, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
        except IOError as err:
            logger.error(err)

    def read_data(self):
        data_storage_path = "./storage/data.json"
        data = {}
        try:
            with open(data_storage_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError) as err:
            logger.error(err)

        output = template.render(data_dict=data)

        try:
            with open("./src/read.html", "w", encoding="utf-8") as file:
                file.write(output)
        except IOError as err:
            logger.error(err)


def run(server=HTTPServer, handler=HttpHandler):
    server_address = ("", 3000)
    http = server(server_address, handler)
    try:
        logger.info("Server started on http://localhost:3000")
        http.serve_forever()
    except KeyboardInterrupt:
        http.server_close()


if __name__ == "__main__":
    run()
