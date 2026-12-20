import os


if __name__ == '__main__':
    os.environ['INSTACART_DEMO'] = '1'

    from app import app

    app.run(host='127.0.0.1', port=5000)
