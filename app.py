import streamlit as st
import numpy_financial as npf
import pandas as pd
import plotly.graph_objects as go

# 1. ตั้งค่าแถบ Browser เป็น SolarACM
st.set_page_config(
    page_title="SolarACM", 
    page_icon="☀️",
    layout="wide"
)

# 2. ส่วนหัวของหน้าจอ
st.title("☀️ Solar Private PPA IRR Calculator")
st.subheader("Developed by: Arattana Bunrassamee")
st.markdown("---")

# --- ส่วนรับข้อมูล (แถบด้านข้าง) ---
with st.sidebar:
    st.title("SolarACM")
    st.header("📋 ข้อมูลโครงการ")
    
    capex = st.number_input("เงินลงทุนทั้งหมด (บาท)", value=10000000.0, step=100000.0)
    system_size = st.number_input("ขนาดติดตั้ง (kWp)", value=404.0)
    pr = st.slider("ประสิทธิภาพระบบ (PR Ratio)", 0.70, 0.90, 0.80)
    sun_hours = st.number_input("ชั่วโมงแดดเฉลี่ยต่อวัน (Peak Sun Hours)", value=4.0)
    
    st.subheader("⚡ อัตราค่าไฟฟ้า")
    base_tariff = st.number_input("ค่าไฟฐาน (บาท/หน่วย)", value=3.80)
    ft = st.number_input("ค่า FT (บาท/หน่วย)", value=0.39)
    discount = st.number_input("ส่วนลดค่าไฟให้ลูกค้า (%)", value=20.0)
    
    st.subheader("⚙️ ค่าใช้จ่ายและการเสื่อมสภาพ")
    om_cost = st.number_input("ค่าบำรุงรักษาต่อปี (O&M Cost)", value=150000.0)
    degradation = st.slider("ค่าการเสื่อมสภาพของแผงต่อปี (%)", 0.0, 1.0, 0.5) / 100
    
    st.markdown("---")
    st.info("By Arattana Bunrassamee")

# --- ส่วนการคำนวณ (30 ปี) ---
years = 30 
annual_gen_first_year = system_size * sun_hours * 365 * pr
effective_tariff = (base_tariff + ft) * (1 - (discount / 100))

cash_flows = [-capex]
year_list = list(range(0, years + 1))

for year in range(1, years + 1):
    gen = annual_gen_first_year * ((1 - degradation) ** (year - 1))
    revenue = gen * effective_tariff
    net_cash_flow = revenue - om_cost
    cash_flows.append(net_cash_flow)

irr = npf.irr(cash_flows)
cumulative_cf = pd.Series(cash_flows).cumsum()
payback_year = next((i for i, val in enumerate(cumulative_cf) if val > 0), None)

# --- ส่วนแสดงผลสรุป ---
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("IRR ของโครงการ (30 ปี)", f"{irr*100:.2f}%")
with col2:
    st.metric("ระยะเวลาคืนทุน", f"{payback_year} ปี" if payback_year else "ไม่คืนทุน")
with col3:
    st.metric("กำไรสุทธิรวม 30 ปี", f"{(sum(cash_flows)):,.0f} บาท")

st.markdown("---")

# กราฟกระแสเงินสด
fig = go.Figure()
fig.add_trace(go.Bar(
    x=year_list, 
    y=cumulative_cf, 
    name="กระแสเงินสดสะสม",
    marker_color=['#1E3A8A' if x < 0 else '#10B981' for x in cumulative_cf]
))
fig.update_layout(
    title="กราฟแสดงกระแสเงินสดสะสมรายปี (SolarACM Model)",
    xaxis_title="ปีที่",
    yaxis_title="จำนวนเงิน (บาท)",
    template="plotly_white"
)
st.plotly_chart(fig, use_container_width=True)

# ตารางข้อมูล
with st.expander("📊 รายละเอียดกระแสเงินสดรายปี (0-30 ปี)"):
    df = pd.DataFrame({
        "ปีที่": year_list,
        "Cash Flow (บาท)": cash_flows,
        "Cumulative (บาท)": cumulative_cf
    })
    st.dataframe(df.style.format("{:,.2f}"), height=600)