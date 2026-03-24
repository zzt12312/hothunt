from flask import Blueprint, request, jsonify
from app.models import XhsHotCache
from datetime import datetime, timedelta
import json
from collections import Counter

bp = Blueprint('trend', __name__)


@bp.route('/trend/data', methods=['GET'])
def get_trend_data():
    days = request.args.get('days', 7, type=int)

    # 获取历史数据
    start_date = datetime.now() - timedelta(days=days)
    caches = XhsHotCache.query.filter(
        XhsHotCache.created_at >= start_date
    ).all()

    # 数据处理
    trend_data = {
        'timeline': [],
        'category_dist': {},
        'top_keywords': [],
        'heat_trend': []
    }

    if not caches:
        return jsonify({
            'code': 0,
            'data': trend_data
        })

    # 按日期聚合
    date_data = {}
    for cache in caches:
        date_str = cache.created_at.strftime('%m-%d')
        if date_str not in date_data:
            date_data[date_str] = {'count': 0, 'items': []}

        data = json.loads(cache.hot_data)
        date_data[date_str]['count'] += len(data)
        date_data[date_str]['items'].extend(data)

    # 排序日期
    sorted_dates = sorted(date_data.keys())
    trend_data['timeline'] = sorted_dates
    trend_data['heat_trend'] = [date_data[d]['count'] for d in sorted_dates]

    # 分类统计（简化版：根据关键词判断分类）
    category_keywords = {
        '美妆': ['美妆', '护肤', '化妆', '口红'],
        '美食': ['美食', '做法', '食谱', '餐厅'],
        '数码': ['手机', '电脑', '数码', 'iPhone'],
        '穿搭': ['穿搭', '衣服', '春季', '搭配'],
        '生活': ['生活', '日常', '居家']
    }

    all_items = []
    for cache in caches:
        all_items.extend(json.loads(cache.hot_data))

    category_count = {cat: 0 for cat in category_keywords}
    for item in all_items:
        title = item.get('title', '')
        for cat, keywords in category_keywords.items():
            if any(k in title for k in keywords):
                category_count[cat] += 1
                break

    trend_data['category_dist'] = category_count

    # TOP关键词
    keywords = [item.get('title', '') for item in all_items]
    keyword_counts = Counter(keywords)
    trend_data['top_keywords'] = [
        {'name': k, 'value': v}
        for k, v in keyword_counts.most_common(30)
    ]

    return jsonify({
        'code': 0,
        'data': trend_data
    })
