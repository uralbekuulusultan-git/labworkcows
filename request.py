class Request:
    def __init__(self, rfile):
        self.rfile = rfile
        self.method = ""
        self.uri = ""
        self.protocol = ""
        self.headers = {}
        self.body = None

        self.get_request_main_line()
        self.parse_headers()
        self.parse_body()

    def read_line(self):
        return self.rfile.readline().decode().strip()
    
    def get_request_main_line(self):
        self.method, self.uri, self.protocol = self.read_line().split()

    def parse_headers(self):
        while True:
            header = self.read_line()

            if not header:
                break
            header_name, header_value = header.split(": ")
            self.headers[header_name] = header_value

    def parse_body(self):
        if 'Content-Length' in self.headers:
            content_length = int(self.headers['Content-Length'])
            self.body = self.rfile.read(content_length)
