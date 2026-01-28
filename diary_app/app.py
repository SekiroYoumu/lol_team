from flask import Flask, render_template, request, jsonify, send_from_directory, make_response
from flask_cors import CORS
import sqlite3
import os
import json
from zhipuai import ZhipuAI
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
from docx import Document
from docx.shared import Inches
import io
from PIL import Image, ImageDraw, ImageFont

# 加载环境变量
load_dotenv()

# 初始化Flask应用
app = Flask(__name__)
CORS(app)  # 添加CORS支持，允许跨域请求

# 配置文件上传
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 初始化智谱AI客户端
client = ZhipuAI(api_key=os.getenv("ZHIPUAI_API_KEY"))

# 数据库初始化
def init_db():
    db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS diary (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        reflection_summary TEXT,
        plan_summary TEXT,
        grid_data TEXT,
        attachments TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')
    
    # 检查是否需要添加attachments列（为了兼容现有数据库）
    cursor.execute("PRAGMA table_info(diary)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'attachments' not in columns:
        cursor.execute('ALTER TABLE diary ADD COLUMN attachments TEXT')
    conn.commit()
    conn.close()

# 调用初始化数据库
init_db()

# 处理AI内容分析（带重试机制）
def process_with_ai(diary_content, max_retries=2):
    for attempt in range(max_retries + 1):
        try:
            print(f"开始处理日记内容，长度: {len(diary_content)}，尝试次数: {attempt + 1}")
            
            # 第一次调用AI：生成九宫格
            grid_prompt = f"""
            请分析以下日记内容，提取今日复盘的关键点，生成九宫格：
            
            日记内容:
            {diary_content}
            
            请提取9个关键点，每个关键点不超过20个字，直接以数组形式返回，不要有其他内容：
            ["关键点1", "关键点2", "关键点3", "关键点4", "关键点5", "关键点6", "关键点7", "关键点8", "关键点9"]
            """
            
            print("正在调用智谱AI生成九宫格...")
            grid_response = client.chat.completions.create(
                model="glm-4", # 使用智谱AI的GLM-4模型（更稳定）
                messages=[
                    {"role": "system", "content": "你是一个帮助分析日记内容的助手，需要提取关键点生成九宫格。请只返回9个关键点数组，不要有其他内容。"},
                    {"role": "user", "content": grid_prompt}
                ],
                temperature=0.7,
                max_tokens=400,
                timeout=30  # 设置30秒超时
            )
            
            # 解析九宫格内容
            grid_content = grid_response.choices[0].message.content.strip()
            print(f"AI九宫格原始响应: {grid_content}")
            
            # 提取数组部分
            import re
            import json
            
            # 尝试直接解析为JSON数组
            grid_data = []
            try:
                # 查找方括号内的内容
                array_match = re.search(r'\[(.*?)\]', grid_content, re.DOTALL)
                if array_match:
                    # 提取数组文本并解析
                    array_text = "[" + array_match.group(1) + "]"
                    grid_data = json.loads(array_text)
                    print(f"成功解析九宫格数组: {grid_data}")
                else:
                    # 如果没有找到数组，尝试按行分割并清理
                    lines = [line.strip() for line in grid_content.split('\n') if line.strip()]
                    for line in lines:
                        # 移除数字序号、引号和逗号
                        clean_line = re.sub(r'^[0-9]+[\.\)、]\s*|^[-*]\s*|[",]', '', line).strip()
                        if clean_line and len(clean_line) <= 20:
                            grid_data.append(clean_line)
                    print(f"按行解析九宫格: {grid_data}")
            except Exception as e:
                print(f"九宫格解析错误: {e}, 原始内容: {grid_content}")
                # 使用基于日记内容的默认值
                default_keywords = ["学习", "工作", "生活", "思考", "成长", "计划", "总结", "反思", "目标"]
                grid_data = default_keywords
            
            # 确保grid_data有9个项目且不为空
            if len(grid_data) < 9:
                # 补充默认内容
                default_items = ["今日收获", "重要事件", "学习内容", "工作进展", "生活感悟", "遇到困难", "解决方案", "心情状态", "明日重点"]
                grid_data.extend(default_items[len(grid_data):9])
            elif len(grid_data) > 9:
                grid_data = grid_data[:9]
            
            # 第二次调用AI：生成明日计划
            plan_prompt = f"""
            请分析以下日记内容，提取或总结明日计划，生成100字左右的计划摘要：
            
            日记内容:
            {diary_content}
            
            请直接返回明日计划摘要，不要有其他内容。
            """
            
            print("正在调用智谱AI生成明日计划...")
            plan_response = client.chat.completions.create(
                model="glm-4", # 使用智谱AI的GLM-4模型
                messages=[
                    {"role": "system", "content": "你是一个帮助分析日记内容的助手，需要提取或总结明日计划。请直接返回计划摘要，不要有其他内容。"},
                    {"role": "user", "content": plan_prompt}
                ],
                temperature=0.7,
                max_tokens=300,
                timeout=30  # 设置30秒超时
            )
            
            # 获取明日计划内容
            plan_summary = plan_response.choices[0].message.content.strip()
            print(f"AI计划摘要: {plan_summary}")
            
            # 生成今日复盘摘要（可以从九宫格内容整合）
            reflection_summary = "今日复盘：" + "，".join([item for item in grid_data if item and len(item.strip()) > 0])[:100]
            
            print("AI处理完成，返回结果")
            return {
                "reflection_summary": reflection_summary,
                "grid_data": grid_data,
                "plan_summary": plan_summary
            }
        except Exception as e:
            print(f"AI处理错误 (尝试 {attempt + 1}/{max_retries + 1}): {e}")
            
            # 如果不是最后一次尝试，继续重试
            if attempt < max_retries:
                import time
                wait_time = (attempt + 1) * 2  # 递增等待时间：2秒、4秒
                print(f"等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
                continue
            
            # 最后一次尝试失败，返回错误信息
            import traceback
            traceback.print_exc()
            
            # 根据错误类型提供更具体的错误信息
            error_message = str(e)
            if "timeout" in error_message.lower():
                error_message = "AI服务响应超时，请稍后重试"
            elif "network" in error_message.lower() or "connection" in error_message.lower():
                error_message = "网络连接异常，请检查网络后重试"
            elif "api" in error_message.lower():
                error_message = "AI服务暂时不可用，请稍后重试"
            else:
                error_message = f"处理失败: {error_message}"
            
            return {
                "reflection_summary": f"处理失败: {error_message}",
                "grid_data": ["网络异常", "请检查连接", "稍后重试", "联系技术支持", "系统维护中", "服务暂停", "请耐心等待", "重新尝试", "检查网络"],
                "plan_summary": f"处理失败: {error_message}"
            }

# 路由：主页
@app.route('/')
def index():
    return render_template('index.html')

# API：处理日记内容
@app.route('/api/process', methods=['POST'])
def process_diary():
    try:
        data = request.json
        diary_content = data.get('diary_content', '')
        
        if not diary_content:
            return jsonify({"success": False, "message": "日记内容不能为空"}), 400
        
        print(f"收到处理请求，内容长度: {len(diary_content)}")
        
        # 调用AI处理
        result = process_with_ai(diary_content)
        
        # 检查AI处理是否成功
        if "处理失败" in result.get('reflection_summary', ''):
            return jsonify({
                "success": False, 
                "message": result.get('reflection_summary', '处理失败'),
                "error": result.get('reflection_summary', '')
            }), 500
        
        print("处理成功，返回结果")
        return jsonify({"success": True, "result": result})
    except Exception as e:
        print(f"API处理错误: {e}")
        return jsonify({"success": False, "message": f"服务器处理出错: {str(e)}"}), 500

# API：文件上传
@app.route('/api/upload', methods=['POST'])
def upload_file():
    """上传附件文件"""
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "没有选择文件"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "message": "没有选择文件"}), 400
        
        if file and allowed_file(file.filename):
            # 生成唯一文件名
            filename = secure_filename(file.filename)
            file_ext = filename.rsplit('.', 1)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}.{file_ext}"
            
            # 确保上传目录存在
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)
            
            # 保存文件
            file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(file_path)
            
            # 返回文件信息
            return jsonify({
                "success": True,
                "filename": unique_filename,
                "original_name": filename,
                "url": f"/static/uploads/{unique_filename}",
                "size": os.path.getsize(file_path)
            })
        else:
            return jsonify({
                "success": False, 
                "message": "不支持的文件类型。支持的格式：png, jpg, jpeg, gif, pdf, doc, docx, txt"
            }), 400
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"上传失败: {str(e)}"
        }), 500

# API：获取上传的文件
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """提供上传文件的访问"""
    return send_from_directory(UPLOAD_FOLDER, filename)

# API：获取历史记录列表
@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查询所有历史记录，按日期倒序排列
        cursor.execute("""
            SELECT id, content, reflection_summary, plan_summary, grid_data, 
                   datetime(created_at, 'localtime') as date 
            FROM diary 
            ORDER BY created_at DESC 
            LIMIT 50
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        # 格式化数据
        entries = []
        for row in rows:
            entries.append({
                'id': row[0],
                'content': row[1][:100] + '...' if len(row[1]) > 100 else row[1],  # 截取前100字符
                'reflection': row[2],
                'plan': row[3],
                'grid_data': json.loads(row[4]) if row[4] else [],
                'date': row[5]
            })
        
        return jsonify({
            "success": True,
            "entries": entries
        })
        
    except Exception as e:
        print(f"获取历史记录错误: {e}")
        return jsonify({
            "success": False,
            "message": "获取历史记录失败",
            "error": str(e)
        }), 500

# API：获取单个日记条目
@app.route('/api/entry/<int:entry_id>', methods=['GET'])
def get_entry(entry_id):
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查询指定ID的日记条目
        cursor.execute("""
            SELECT id, content, reflection_summary, plan_summary, grid_data, 
                   datetime(created_at, 'localtime') as date 
            FROM diary 
            WHERE id = ?
        """, (entry_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return jsonify({
                "success": False,
                "message": "未找到指定的日记条目"
            }), 404
        
        # 格式化数据
        entry = {
            'id': row[0],
            'content': row[1],
            'reflection': row[2],
            'plan': row[3],
            'grid_data': json.loads(row[4]) if row[4] else [],
            'date': row[5]
        }
        
        return jsonify({
            "success": True,
            "entry": entry
        })
        
    except Exception as e:
        print(f"获取日记条目错误: {e}")
        return jsonify({
            "success": False,
            "message": "获取日记条目失败",
            "error": str(e)
        }), 500

# 日历页面路由
@app.route('/calendar')
def calendar():
    return render_template('calendar.html')

# API：按月份获取日记数据
@app.route('/api/calendar/<int:year>/<int:month>', methods=['GET'])
def get_calendar_data(year, month):
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查询指定月份的所有日记
        cursor.execute("""
            SELECT id, content, reflection_summary, plan_summary, grid_data,
                   date(created_at, 'localtime') as date,
                   datetime(created_at, 'localtime') as datetime
            FROM diary 
            WHERE strftime('%Y', created_at, 'localtime') = ? 
            AND strftime('%m', created_at, 'localtime') = ?
            ORDER BY created_at DESC
        """, (str(year), str(month).zfill(2)))
        
        rows = cursor.fetchall()
        conn.close()
        
        # 按日期组织数据
        calendar_data = {}
        for row in rows:
            date = row[5]  # date字段
            if date not in calendar_data:
                calendar_data[date] = []
            
            calendar_data[date].append({
                'id': row[0],
                'content': row[1][:50] + '...' if len(row[1]) > 50 else row[1],
                'reflection': row[2],
                'plan': row[3],
                'grid_data': json.loads(row[4]) if row[4] else [],
                'datetime': row[6]
            })
        
        return jsonify({
            "success": True,
            "calendar_data": calendar_data
        })
        
    except Exception as e:
        print(f"获取日历数据错误: {e}")
        return jsonify({
            "success": False,
            "message": "获取日历数据失败",
            "error": str(e)
        }), 500

# API：按日期获取日记详情
@app.route('/api/diary/date/<date>', methods=['GET'])
def get_diary_by_date(date):
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查询指定日期的所有日记
        cursor.execute("""
            SELECT id, content, reflection_summary, plan_summary, grid_data, attachments,
                   datetime(created_at, 'localtime') as datetime
            FROM diary 
            WHERE date(created_at, 'localtime') = ?
            ORDER BY created_at DESC
        """, (date,))
        
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            return jsonify({
                "success": False,
                "message": "该日期没有日记记录"
            }), 404
        
        # 格式化数据
        entries = []
        for row in rows:
            # 解析附件数据
            attachments = []
            if row[5]:  # attachments字段
                try:
                    attachments = json.loads(row[5])
                except:
                    attachments = []
            
            entries.append({
                'id': row[0],
                'date': date,
                'content': row[1],
                'reflection': row[2],
                'plan': row[3],
                'grid_data': json.loads(row[4]) if row[4] else [],
                'attachments': attachments,
                'datetime': row[6]
            })
        
        return jsonify({
            "success": True,
            "entries": entries,
            "date": date
        })
        
    except Exception as e:
        print(f"获取日期日记错误: {e}")
        return jsonify({
            "success": False,
            "message": "获取日记失败",
            "error": str(e)
        }), 500

# API：删除日记
@app.route('/api/diary/<int:diary_id>', methods=['DELETE'])
def delete_diary(diary_id):
    try:
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查日记是否存在
        cursor.execute("SELECT id FROM diary WHERE id = ?", (diary_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({
                "success": False,
                "message": "日记不存在"
            }), 404
        
        # 删除日记
        cursor.execute("DELETE FROM diary WHERE id = ?", (diary_id,))
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "日记删除成功"
        })
        
    except Exception as e:
        print(f"删除日记错误: {e}")
        return jsonify({
            "success": False,
            "message": "删除日记失败",
            "error": str(e)
        }), 500

# API：更新日记内容
@app.route('/api/diary/<int:diary_id>', methods=['PUT'])
def update_diary(diary_id):
    try:
        data = request.get_json()
        content = data.get('content', '').strip()
        reflection_summary = data.get('reflection_summary', '').strip()
        plan_summary = data.get('plan_summary', '').strip()
        grid_data = data.get('grid_data', [])
        
        if not content:
            return jsonify({
                "success": False,
                "message": "日记内容不能为空"
            }), 400
        
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查日记是否存在
        cursor.execute("SELECT id FROM diary WHERE id = ?", (diary_id,))
        if not cursor.fetchone():
            conn.close()
            return jsonify({
                "success": False,
                "message": "日记不存在"
            }), 404
        
        # 更新日记
        cursor.execute("""
            UPDATE diary 
            SET content = ?, reflection_summary = ?, plan_summary = ?, grid_data = ?
            WHERE id = ?
        """, (content, reflection_summary, plan_summary, json.dumps(grid_data, ensure_ascii=False), diary_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "日记更新成功"
        })
        
    except Exception as e:
        print(f"更新日记错误: {e}")
        return jsonify({
            "success": False,
            "message": "更新日记失败",
            "error": str(e)
        }), 500

@app.route('/api/diary/save', methods=['POST'])
def save_diary():
    """保存或更新日记"""
    try:
        data = request.get_json()
        diary_content = data.get('diary_content', '')
        reflection_summary = data.get('reflection_summary', '')
        plan_summary = data.get('plan_summary', '')
        grid_data = data.get('grid_data', [])
        attachments = data.get('attachments', [])
        
        if not diary_content.strip():
            return jsonify({
                "success": False,
                "message": "日记内容不能为空"
            }), 400
        
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取今天的日期
        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        
        # 检查今天是否已有日记 - 使用created_at字段进行日期比较
        cursor.execute("SELECT id FROM diary WHERE date(created_at, 'localtime') = ?", (today,))
        existing_entry = cursor.fetchone()
        
        if existing_entry:
            # 更新现有日记
            cursor.execute("""
                UPDATE diary 
                SET content = ?, reflection_summary = ?, plan_summary = ?, grid_data = ?, attachments = ?
                WHERE date(created_at, 'localtime') = ?
            """, (diary_content, reflection_summary, plan_summary, json.dumps(grid_data, ensure_ascii=False), json.dumps(attachments, ensure_ascii=False), today))
        else:
            # 创建新日记 - 不插入date字段，使用created_at的默认值
            cursor.execute("""
                INSERT INTO diary (content, reflection_summary, plan_summary, grid_data, attachments)
                VALUES (?, ?, ?, ?, ?)
            """, (diary_content, reflection_summary, plan_summary, json.dumps(grid_data, ensure_ascii=False), json.dumps(attachments, ensure_ascii=False)))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "日记保存成功"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"保存失败: {str(e)}"
        }), 500

# API：为指定日期添加新日记
@app.route('/api/diary/add', methods=['POST'])
def add_diary_for_date():
    try:
        data = request.get_json()
        content = data.get('content', '').strip()
        date = data.get('date', '').strip()  # 格式: YYYY-MM-DD
        
        if not content:
            return jsonify({
                "success": False,
                "message": "日记内容不能为空"
            }), 400
            
        if not date:
            return jsonify({
                "success": False,
                "message": "日期不能为空"
            }), 400
        
        # 使用AI处理内容
        ai_result = process_with_ai(content)
        
        db_path = os.path.join(os.path.dirname(__file__), 'data', 'diary.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 插入新日记，指定创建时间为指定日期
        cursor.execute("""
            INSERT INTO diary (content, reflection_summary, plan_summary, grid_data, created_at)
            VALUES (?, ?, ?, ?, datetime(?, 'start of day', '+12 hours'))
        """, (
            content,
            ai_result['reflection_summary'],
            ai_result['plan_summary'],
            json.dumps(ai_result['grid_data'], ensure_ascii=False),
            date
        ))
        
        diary_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "日记添加成功",
            "diary_id": diary_id,
            "reflection_summary": ai_result['reflection_summary'],
            "plan_summary": ai_result['plan_summary'],
            "grid_data": ai_result['grid_data']
        })
        
    except Exception as e:
        print(f"添加日记错误: {e}")
        return jsonify({
            "success": False,
            "message": "添加日记失败",
            "error": str(e)
        }), 500

@app.route('/api/export/word/<int:diary_id>', methods=['GET'])
def export_word(diary_id):
    """导出日记为Word文档"""
    try:
        conn = sqlite3.connect('data/diary.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT content, reflection_summary, plan_summary, grid_data, attachments, created_at 
            FROM diary WHERE id = ?
        ''', (diary_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return jsonify({"success": False, "message": "日记不存在"}), 404
        
        content, reflection_summary, plan_summary, grid_data, attachments, created_at = result
        
        # 创建Word文档
        doc = Document()
        
        # 添加标题
        title = doc.add_heading(f'日记 - {created_at}', 0)
        
        # 添加日记内容
        if content:
            doc.add_heading('日记内容', level=1)
            doc.add_paragraph(content)
        
        # 添加反思总结
        if reflection_summary:
            doc.add_heading('反思总结', level=1)
            doc.add_paragraph(reflection_summary)
        
        # 添加计划总结
        if plan_summary:
            doc.add_heading('计划总结', level=1)
            doc.add_paragraph(plan_summary)
        
        # 添加网格数据
        if grid_data:
            try:
                grid_json = json.loads(grid_data)
                if grid_json:
                    doc.add_heading('网格数据', level=1)
                    for item in grid_json:
                        doc.add_paragraph(f"• {item.get('text', '')}")
            except:
                pass
        
        # 添加附件信息
        if attachments:
            try:
                attachments_json = json.loads(attachments)
                if attachments_json:
                    doc.add_heading('附件', level=1)
                    for attachment in attachments_json:
                        doc.add_paragraph(f"• {attachment.get('original_name', '')}")
            except:
                pass
        
        # 保存到内存
        doc_io = io.BytesIO()
        doc.save(doc_io)
        doc_io.seek(0)
        
        # 创建响应
        response = make_response(doc_io.getvalue())
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        response.headers['Content-Disposition'] = f'attachment; filename=diary_{diary_id}_{created_at}.docx'
        
        return response
        
    except Exception as e:
        return jsonify({"success": False, "message": f"导出失败: {str(e)}"}), 500

@app.route('/api/export/png/<int:diary_id>', methods=['GET'])
def export_png(diary_id):
    """导出日记为PNG图片"""
    try:
        conn = sqlite3.connect('data/diary.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT content, reflection_summary, plan_summary, grid_data, attachments, created_at 
            FROM diary WHERE id = ?
        ''', (diary_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            return jsonify({"success": False, "message": "日记不存在"}), 404
        
        content, reflection_summary, plan_summary, grid_data, attachments, created_at = result
        
        # 创建图片
        width = 800
        margin = 40
        line_height = 30
        font_size = 16
        
        # 尝试使用系统字体
        try:
            font = ImageFont.truetype("msyh.ttc", font_size)  # 微软雅黑
        except:
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                font = ImageFont.load_default()
        
        # 计算所需高度
        lines = []
        lines.append(f"日记 - {created_at}")
        lines.append("")
        
        if content:
            lines.append("日记内容:")
            # 处理长文本换行
            content_lines = content.split('\n')
            for line in content_lines:
                if len(line) > 50:
                    # 简单的换行处理
                    for i in range(0, len(line), 50):
                        lines.append(line[i:i+50])
                else:
                    lines.append(line)
            lines.append("")
        
        if reflection_summary:
            lines.append("反思总结:")
            summary_lines = reflection_summary.split('\n')
            for line in summary_lines:
                if len(line) > 50:
                    for i in range(0, len(line), 50):
                        lines.append(line[i:i+50])
                else:
                    lines.append(line)
            lines.append("")
        
        if plan_summary:
            lines.append("计划总结:")
            plan_lines = plan_summary.split('\n')
            for line in plan_lines:
                if len(line) > 50:
                    for i in range(0, len(line), 50):
                        lines.append(line[i:i+50])
                else:
                    lines.append(line)
            lines.append("")
        
        if grid_data:
            try:
                grid_json = json.loads(grid_data)
                if grid_json:
                    lines.append("网格数据:")
                    for item in grid_json:
                        lines.append(f"• {item.get('text', '')}")
                    lines.append("")
            except:
                pass
        
        if attachments:
            try:
                attachments_json = json.loads(attachments)
                if attachments_json:
                    lines.append("附件:")
                    for attachment in attachments_json:
                        lines.append(f"• {attachment.get('original_name', '')}")
            except:
                pass
        
        height = len(lines) * line_height + margin * 2
        
        # 创建图片
        img = Image.new('RGB', (width, height), color='white')
        draw = ImageDraw.Draw(img)
        
        # 绘制文本
        y = margin
        for line in lines:
            draw.text((margin, y), line, fill='black', font=font)
            y += line_height
        
        # 保存到内存
        img_io = io.BytesIO()
        img.save(img_io, format='PNG')
        img_io.seek(0)
        
        # 创建响应
        response = make_response(img_io.getvalue())
        response.headers['Content-Type'] = 'image/png'
        response.headers['Content-Disposition'] = f'attachment; filename=diary_{diary_id}_{created_at}.png'
        
        return response
        
    except Exception as e:
        return jsonify({"success": False, "message": f"导出失败: {str(e)}"}), 500

# 启动应用
if __name__ == '__main__':
    init_db()
    app.run(debug=True)