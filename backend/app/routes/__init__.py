from flask import Flask


def register_routes(app: Flask):
    from app.routes import video, xhs, feishu, trend

    app.register_blueprint(video.bp, url_prefix='/api')
    app.register_blueprint(xhs.bp, url_prefix='/api')
    app.register_blueprint(feishu.bp, url_prefix='/api')
    app.register_blueprint(trend.bp, url_prefix='/api')
