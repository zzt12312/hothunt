from flask import Blueprint, request, jsonify
from app.services.feishu import feishu_client
from app.services.minimax import minimax_client
from app.services.openclaw import openclaw_client
from app.models import db, FeishuConfig
from apscheduler.schedulers.background import BackgroundScheduler
import json

bp = Blueprint('feishu', __name__)
scheduler = BackgroundScheduler()


def send_daily_summary():
    """发送每日汇总"""
    config = FeishuConfig.query.first()
    if not config or not config.push_enabled or not config.webhook_url:
        return

    # 获取小红书热点
    resp = openclaw_client.get_xhs_hot()
    if resp.get('code') != 0:
        return

    hot_data = resp.get('data', [])

    # AI总结
    summary = minimax_client.analyze_hot(hot_data[:20])

    # 发送飞书
    feishu_client.send_message(summary, config.webhook_url)


@bp.route('/feishu/config', methods=['GET'])
def get_feishu_config():
    config = FeishuConfig.query.first()
    if not config:
        return jsonify({
            'code': 0,
            'data': {
                'webhook_url': '',
                'push_enabled': False,
                'push_hour': 9,
                'push_minute': 0
            }
        })

    return jsonify({
        'code': 0,
        'data': {
            'webhook_url': config.webhook_url,
            'push_enabled': config.push_enabled,
            'push_hour': config.push_hour,
            'push_minute': config.push_minute
        }
    })


@bp.route('/feishu/config', methods=['POST'])
def set_feishu_config():
    data = request.get_json()

    config = FeishuConfig.query.first()
    if not config:
        config = FeishuConfig()
        db.session.add(config)

    config.webhook_url = data.get('webhook_url', '')
    config.push_enabled = data.get('push_enabled', False)
    config.push_hour = data.get('push_hour', 9)
    config.push_minute = data.get('push_minute', 0)
    db.session.commit()

    # 更新定时任务
    if scheduler.get_job('daily_feishu_push'):
        scheduler.remove_job('daily_feishu_push')

    if config.push_enabled:
        scheduler.add_job(
            send_daily_summary,
            'cron',
            hour=config.push_hour,
            minute=config.push_minute,
            id='daily_feishu_push'
        )

    return jsonify({'code': 0, 'message': '配置成功'})


@bp.route('/feishu/send', methods=['POST'])
def send_feishu_message():
    config = FeishuConfig.query.first()
    if not config or not config.webhook_url:
        return jsonify({'code': 1, 'message': '未配置飞书Webhook'}), 400

    send_daily_summary()
    return jsonify({'code': 0, 'message': '发送成功'})
