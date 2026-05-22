from random import sample
from socketserver import StreamRequestHandler, TCPServer, ThreadingMixIn
from urllib.parse import parse_qs

from request import Request


def generate_numbers(numbers_count):
    return sample(range(1, 10), numbers_count)


def guess_numbers(secret, actual):
    if len(actual) != len(secret):
        return f'Error: enter exactly {len(secret)} numbers.'

    numbers = []
    for item in actual:
        if not item.isdigit():
            return 'Error: use only numbers.'

        number = int(item)
        if number < 1 or number > 9:
            return 'Error: numbers must be from 1 to 9.'

        numbers.append(number)

    if len(numbers) != len(set(numbers)):
        return 'Error: numbers must not repeat.'

    bulls = 0
    cows = 0
    for index in range(len(secret)):
        if numbers[index] == secret[index]:
            bulls += 1
        elif numbers[index] in secret:
            cows += 1

    if bulls == len(secret):
        return 'You got it right!'

    return f'You got {bulls} bulls, {cows} cows.'


secret_nums = generate_numbers(4)


class BullsAndCowsTCPHandler(StreamRequestHandler):
    def handle(self):
        request = Request(self.rfile)
        status_code, response_body = self.get_response_body(request)
        response_body_length = str(len(response_body.encode()))

        response = [
            f'HTTP/1.1 {status_code}',
            'Content-Type: text/html; charset=utf-8',
            f'Content-Length: {response_body_length}',
            'Connection: close',
            '',
            response_body
        ]
        self.wfile.write('\r\n'.join(response).encode())

    @staticmethod
    def get_response_body(request):
        if request.uri != '/':
            return '404 NOT FOUND', '<h1 style="color: red;">NOT FOUND</h1>'

        message = ''
        if request.method == 'POST':
            body = request.body.decode() if request.body else ''
            form_data = parse_qs(body)
            numbers_text = form_data.get('numbers', [''])[0]
            actual_nums = numbers_text.split()
            message = guess_numbers(secret_nums, actual_nums)

        response_body = f'''
            <h1>Bulls and Cows</h1>
            <p>Can you guess 4 numbers? Enter them below separated with spaces:</p>
            <form method="POST" action="/">
                <input type="text" name="numbers"/>
                <input type="submit" value="Send"/>
            </form>
            <p>{message}</p>
        '''
        return '200 OK', response_body


class ThreadedTCPServer(ThreadingMixIn, TCPServer):
    pass


HOST, PORT = 'localhost', 8001
TCPServer.allow_reuse_address = True

if __name__ == '__main__':
    with ThreadedTCPServer((HOST, PORT), BullsAndCowsTCPHandler) as server:
        server.serve_forever()
