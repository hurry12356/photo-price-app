from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import requests
import json
import os
from urllib.parse import quote
from PIL import Image
import io

app = Flask(__name__)
CORS(app)

DEEPSEEK_API_KEY = "你的智谱API Key"  
DEEPSEEK_API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

app.config['UPLOAD_FOLDER'] = 'static'

def analyze_product_image(base64_image):
    """调用智谱GLM-4V模型分析商品图片"""
    
    # 去掉base64前缀
    if base64_image.startswith('data:image'):
        base64_image = base64_image.split(',')[1]
    
    # 压缩图片
    try:
        image_data = base64.b64decode(base64_image)
        img = Image.open(io.BytesIO(image_data))
        max_size = 500
        ratio = min(max_size / img.width, max_size / img.height, 1.0)
        if ratio < 1.0:
            new_size = (int(img.width * ratio), int(img.height * ratio))
            img = img.resize(new_size, Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=75, optimize=True)
        base64_image = base64.b64encode(buffer.getvalue()).decode('utf-8')
        print("图片压缩完成")
    except Exception as e:
        print(f"图片压缩失败: {e}")
    
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": "glm-4v-plus",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    },
                    {
                        "type": "text",
                        "text": """请仔细分析这张商品图片，返回JSON格式（不要有其他文字）。注意：「name」是商品的具体名称，如「气垫梳」「运动鞋」「保温杯」；「category」是品类，如「梳子」「鞋子」「杯子」；「brand」是品牌，如果没有则留空。

{
    "name": "商品具体名称",
    "brand": "品牌",
    "category": "品类",
    "color": ["颜色1", "颜色2"],
    "keywords": ["搜索关键词1", "关键词2"],
    "search_term": "最适合搜索的短词",
    "price_range": "推测价格范围",
    "description": "简短描述"
}"""
                    }
                ]
            }
        ],
        "max_tokens": 500,
        "temperature": 0.3
    }
    
    try:
        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        content = result['choices'][0]['message']['content']
        content = content.strip()
        if content.startswith('```json'):
            content = content[7:]
        if content.startswith('```'):
            content = content[3:]
        if content.endswith('```'):
            content = content[:-3]
        content = content.strip()
        product_info = json.loads(content)
        return product_info
    except Exception as e:
        print(f"API错误: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"响应内容: {e.response.text}")
        return {
            "name": "识别失败",
            "brand": "",
            "category": "商品",
            "color": [],
            "keywords": ["商品"],
            "search_term": "商品",
            "price_range": "未知",
            "description": "识别失败，请重试"
        }

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.json
    base64_image = data.get('image', '')
    if not base64_image:
        return jsonify({'error': '未收到图片'}), 400
    product_info = analyze_product_image(base64_image)
    search_term = product_info.get('search_term', '商品')
    encoded_term = quote(search_term)
    platforms = {
        '淘宝': f'https://s.taobao.com/search?q={encoded_term}',
        '京东': f'https://search.jd.com/Search?keyword={encoded_term}',
        '拼多多': f'https://yangkeduo.com/search?q={encoded_term}',
        '抖音商城': f'https://haohuo.jinritemai.com/search?keyword={encoded_term}'
    }
    return jsonify({
        'success': True,
        'product': product_info,
        'platforms': platforms,
        'search_term': search_term
    })

if __name__ == '__main__':
    if not os.path.exists('static'):
        os.makedirs('static')
    print("=" * 50)
    print("启动拍照比价助手")
    print("访问地址: http://localhost:5001")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5001)