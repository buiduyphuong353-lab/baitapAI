import streamlit as st
import pandas as pd
import json
import os
import random
from datetime import datetime, timedelta

# Tên file chứa dữ liệu giả lập từ cảm biến DHT11
FILE_NAME = 'sensor_data.json'

# --- 1. HÀM KHỞI TẠO DỮ LIỆU GIẢ LẬP ---
def generate_dummy_data():
    """Tạo file JSON chứa dữ liệu nhiệt độ và độ ẩm ngẫu nhiên nếu file chưa tồn tại."""
    data = []
    now = datetime.now()
    for i in range(20): # Tạo 20 mốc thời gian, mỗi mốc cách nhau 5 phút
        time_str = (now - timedelta(minutes=5*(20-i))).strftime('%Y-%m-%d %H:%M:%S')
        # Nhiệt độ ngẫu nhiên từ 25 đến 32 độ C (có mốc > 30 độ để test cảnh báo)
        temp = round(random.uniform(25.0, 32.0), 1) 
        # Độ ẩm ngẫu nhiên từ 60% đến 90%
        hum = round(random.uniform(60.0, 90.0), 1)
        data.append({"time": time_str, "temperature": temp, "humidity": hum})
    
    with open(FILE_NAME, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

if not os.path.exists(FILE_NAME):
    generate_dummy_data()

# --- 2. HÀM ĐỌC VÀ XỬ LÝ DỮ LIỆU JSON ---
def load_data():
    """Đọc dữ liệu từ file JSON và chuyển đổi thành Pandas DataFrame."""
    with open(FILE_NAME, 'r', encoding='utf-8') as f:
        data = json.load(f)
    df = pd.DataFrame(data)
    
    # Chuyển đổi cột 'time' sang định dạng datetime để vẽ trục X chuẩn xác
    df['time'] = pd.to_datetime(df['time'])
    # Thiết lập cột 'time' làm chỉ mục (index) cho biểu đồ của Streamlit
    df.set_index('time', inplace=True)
    return df

# Tải dữ liệu vào biến df
df = load_data()

# --- 3. XÂY DỰNG GIAO DIỆN WEB VỚI STREAMLIT ---
# Cấu hình trang (tiêu đề tab, layout rộng)
st.set_page_config(page_title="Dashboard Vườn Ươm", layout="wide")

st.title("🌱 Bảng Điều Khiển Giám Sát Vườn Ươm")
st.markdown("Ứng dụng theo dõi dữ liệu nhiệt độ và độ ẩm từ cảm biến DHT11 theo thời gian thực.")

st.divider() # Đường kẻ ngang phân cách

# --- 4. TÍNH NĂNG CẢNH BÁO NHIỆT ĐỘ ---
# Lấy giá trị nhiệt độ mới nhất (dòng cuối cùng của DataFrame)
latest_temp = df['temperature'].iloc[-1] 
latest_time = df.index[-1].strftime('%H:%M:%S')

# Kiểm tra điều kiện: Nếu vượt 30 độ C thì hiển thị dòng chữ màu đỏ (st.error)
if latest_temp > 30.0:
    st.error(f"⚠️ CẢNH BÁO ĐỎ: Nhiệt độ lúc {latest_time} đang là {latest_temp}°C. Vượt ngưỡng an toàn (30°C)!")
else:
    st.success(f"✅ Môi trường ổn định. Nhiệt độ hiện tại: {latest_temp}°C")

# --- 5. HIỂN THỊ BẢNG VÀ BIỂU ĐỒ ---
# Chia giao diện làm 2 cột: Cột trái (1 phần) cho Bảng, Cột phải (2 phần) cho Biểu đồ
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📋 Bảng Dữ Liệu Cảm Biến")
    # Hiển thị DataFrame dưới dạng bảng tương tác
    st.dataframe(df, use_container_width=True)

with col2:
    st.subheader("📈 Biểu Đồ Biến Thiên Môi Trường")
    # Vẽ biểu đồ đường (line chart) trực quan cho cả 2 thông số
    st.line_chart(df[['temperature', 'humidity']])
    
st.caption("Dữ liệu được cập nhật từ file sensor_data.json")
