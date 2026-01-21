import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- 1. 设置网页标题 ---
st.set_page_config(page_title="家姐猪扒-记账本", page_icon="💰")

# --- 2. 数据库设置 (自动创建，无需安装) ---
# 这段代码会自动在文件夹里生成一个叫 account.db 的文件用来存数据
conn = sqlite3.connect('account.db', check_same_thread=False)
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS records
             (date TEXT, type TEXT, category TEXT, amount REAL, note TEXT)''')
conn.commit()

# --- 3. 侧边栏：记一笔 ---
st.sidebar.title("✏️ 记一笔")
with st.sidebar.form("entry_form", clear_on_submit=True):
    # 输入框
    date = st.date_input("日期", datetime.now())
    r_type = st.selectbox("收/支", ["支出", "收入"])
    # 这里为了方便你，我预设了一些可能用到的分类
    category = st.selectbox("分类", ["食材进货", "门店租金", "人工成本", "餐饮收入", "日常开销", "其他"])
    amount = st.number_input("金额 (元)", min_value=0.0, step=1.0)
    note = st.text_input("备注 (例如：猪肉涨价了)")
    
    submitted = st.form_submit_button("提交保存")
    
    if submitted:
        # 把数据存入数据库
        c.execute("INSERT INTO records VALUES (?,?,?,?,?)", 
                  (date, r_type, category, amount, note))
        conn.commit()
        st.sidebar.success("记账成功！")

# --- 4. 主界面：看账本 ---
st.title("📊 家姐猪扒 - 财务管家")

# 从数据库读取所有数据
df = pd.read_sql_query("SELECT * FROM records", conn)

if not df.empty:
    # 算一下总账
    total_in = df[df['type'] == '收入']['amount'].sum()
    total_out = df[df['type'] == '支出']['amount'].sum()
    balance = total_in - total_out

    # 展示三个大数字
    col1, col2, col3 = st.columns(3)
    col1.metric("总收入", f"¥{total_in:,.2f}")
    col2.metric("总支出", f"¥{total_out:,.2f}")
    col3.metric("净利润/结余", f"¥{balance:,.2f}", delta_color="normal")

    st.markdown("---") # 分割线

    # 展示详细表格
    st.subheader("📝 账目明细")
    # 把最新的账目排在最前面
    st.dataframe(df.sort_values(by="date", ascending=False), use_container_width=True)
    
    # 增加一个删除数据的按钮（防止手滑记错）
    st.caption("如果要删除数据，直接把文件夹里的 account.db 删掉即可重置所有数据。")

else:
    st.info("👋 欢迎！现在还没有账目，请在左边的侧边栏记下第一笔账吧。")

# 关闭数据库连接
# conn.close() (在Streamlit中通常保持连接)