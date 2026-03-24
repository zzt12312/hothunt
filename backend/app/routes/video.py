import re
from flask import Blueprint, request, jsonify
from app.services.openclaw import openclaw_client
from app.services.minimax import minimax_client
from app.models import db, VideoHistory

bp = Blueprint('video', __name__)


def parse_bilibili_url(url: str) -> str:
    """提取B站视频BV号"""
    bv_pattern = r'BV[\w]+'
    match = re.search(bv_pattern, url)
    return match.group(0) if match else None


@bp.route('/video/summary', methods=['POST'])
def video_summary():
    data = request.get_json()
    url = data.get('url', '')

    bv_id = parse_bilibili_url(url)
    if not bv_id:
        return jsonify({'code': 1, 'message': '无效的B站链接'}), 400

    # 检查缓存
    cached = VideoHistory.query.filter_by(bv_id=bv_id).first()
    if cached:
        return jsonify({
            'code': 0,
            'data': {
                'video_info': {
                    'title': cached.title,
                    'author': cached.author
                },
                'summary': cached.summary,
                'from_cache': True
            }
        })

    # 获取视频信息
    video_data = openclaw_client.get_bilibili_video(bv_id)
    if video_data.get('code') != 0:
        return jsonify({'code': 1, 'message': '获取视频信息失败'}), 500

    video_info = video_data.get('data', {})

    # 获取字幕
    subtitle_data = openclaw_client.get_bilibili_subtitle(bv_id)
    subtitles = subtitle_data.get('data', {}).get('subtitles', [])

    if not subtitles:
        return jsonify({
            'code': 1,
            'message': '该视频无字幕，无法生成摘要'
        }), 400

    # 合并字幕文本
    full_text = ' '.join([sub.get('content', '') for sub in subtitles])

    # 生成摘要
    summary = minimax_client.generate_summary(full_text[:5000])

    # 保存到数据库
    history = VideoHistory(
        bv_id=bv_id,
        title=video_info.get('title'),
        author=video_info.get('author', ''),
        summary=summary,
        raw_text=full_text[:5000]
    )
    db.session.add(history)
    db.session.commit()

    return jsonify({
        'code': 0,
        'data': {
            'video_info': {
                'title': video_info.get('title'),
                'author': video_info.get('author'),
                'duration': video_info.get('duration')
            },
            'summary': summary,
            'from_cache': False
        }
    })


@bp.route('/video/history', methods=['GET'])
def video_history():
    page = request.args.get('page', 1, type=int)
    size = request.args.get('size', 10, type=int)

    pagination = VideoHistory.query.order_by(
        VideoHistory.created_at.desc()
    ).paginate(page=page, per_page=size)

    return jsonify({
        'code': 0,
        'data': {
            'list': [{
                'bv_id': item.bv_id,
                'title': item.title,
                'author': item.author,
                'summary': item.summary[:100] + '...' if len(item.summary) > 100 else item.summary,
                'created_at': item.created_at.isoformat()
            } for item in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages
        }
    })