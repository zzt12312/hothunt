from flask import Blueprint, request, jsonify
from app.services.openclaw import openclaw_client
from app.services.minimax import minimax_client
from app.models import db, XhsHotCache
from datetime import datetime, timedelta
import json

bp = Blueprint('xhs', __name__)


@bp.route('/xhs/hot', methods=['GET'])
def get_xhs_hot():
    # 检查缓存（1小时内）
    cache = XhsHotCache.query.order_by(
        XhsHotCache.created_at.desc()
    ).first()

    if cache and (datetime.now() - cache.created_at) < timedelta(hours=1):
        hot_data = json.loads(cache.hot_data)
        return jsonify({
            'code': 0,
            'data': {
                'list': hot_data,
                'from_cache': True,
                'created_at': cache.created_at.isoformat()
            }
        })

    # 调用OpenClaw获取热点
    resp = openclaw_client.get_xhs_hot()
    if resp.get('code') != 0:
        return jsonify({'code': 1, 'message': '获取热点失败'}), 500

    hot_data = resp.get('data', [])

    # 保存到缓存
    cache = XhsHotCache(
        hot_data=json.dumps(hot_data, ensure_ascii=False)
    )
    db.session.add(cache)
    db.session.commit()

    return jsonify({
        'code': 0,
        'data': {
            'list': hot_data,
            'from_cache': False,
            'created_at': cache.created_at.isoformat()
        }
    })


@bp.route('/xhs/summary', methods=['GET'])
def get_xhs_summary():
    # 获取最新缓存
    cache = XhsHotCache.query.order_by(
        XhsHotCache.created_at.desc()
    ).first()

    if not cache:
        return jsonify({'code': 1, 'message': '暂无数据'}), 404

    if cache.ai_summary:
        return jsonify({
            'code': 0,
            'data': {
                'summary': cache.ai_summary,
                'created_at': cache.created_at.isoformat()
            }
        })

    # 生成AI总结
    hot_data = json.loads(cache.hot_data)
    summary = minimax_client.analyze_hot(hot_data[:20])

    # 保存总结
    cache.ai_summary = summary
    db.session.commit()

    return jsonify({
        'code': 0,
        'data': {
            'summary': summary,
            'created_at': cache.created_at.isoformat()
        }
    })
