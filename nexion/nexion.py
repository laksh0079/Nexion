import sys
from .lexer import Lexer
from .parser import Parser
from .interpreter import Interpreter


def main():
    if len(sys.argv) > 1:
        filename = sys.argv[1]
    else:
        filename = "/storage/emulated/0/nexion/examples/hello.nxn"

    try:
        with open(filename, encoding="utf-8") as file:
            source = file.read()

        lexer = Lexer(source)
        tokens = lexer.scan_tokens()
        statements = Parser(tokens).parse()
        Interpreter(statements).run()

    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()