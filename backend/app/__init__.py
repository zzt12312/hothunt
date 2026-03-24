from flask import Flask
from flask_cors import CORS
from app.config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app)

    # 健康检查路由
    @app.route('/api/health')
    def health_check():
        return {'status': 'ok'}

    from app.routes import register_routes
    register_routes(app)

    return app
