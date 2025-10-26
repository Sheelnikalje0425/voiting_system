from app import create_app
from config.settings import Config

app = create_app()

if __name__ == '__main__':
    print("🚀 Starting Smart Election System...")
    print(f"📧 Access the application at: http://{Config.HOST}:{Config.PORT}")
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )