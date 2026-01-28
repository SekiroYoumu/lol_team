import sqlite3

# 检查数据库表结构
conn = sqlite3.connect('data/diary.db')
cursor = conn.cursor()

# 获取所有表名
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("数据库中的表:", tables)

# 检查diary表的结构
if tables:
    cursor.execute("PRAGMA table_info(diary);")
    columns = cursor.fetchall()
    print("\ndiary表的结构:")
    for col in columns:
        print(f"  {col[1]} ({col[2]})")
    
    # 查看diary表中的数据
    cursor.execute("SELECT id, datetime(created_at, 'localtime') as date, content FROM diary LIMIT 5;")
    entries = cursor.fetchall()
    print(f"\ndiary表中的数据 (前5条):")
    for entry in entries:
        print(f"  ID: {entry[0]}, Date: {entry[1]}, Content: {entry[2][:50]}...")

conn.close()