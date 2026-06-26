import streamlit as st

# 1. CẤU HÌNH TRANG & GIAO DIỆN
st.set_page_config(
    page_title="APP Thẩm Định Tín Dụng Cho KHCN Online",
    page_icon="🏦",
    layout="wide"
)

# Tiêu đề chính của ứng dụng
st.title("🏦 CreVal - Hệ thống Thẩm định Khoản vay Cá nhân")
st.caption("Ứng dụng hỗ trợ quyết định và chấm điểm tín dụng tự động dựa trên rủi ro")
st.markdown("---")

# 2. THANH ĐIỀU HƯỚNG BÊN TRÁI (SIDEBAR) - CẤU HÌNH CHÍNH SÁCH RỦI RO
st.sidebar.header("⚙️ Cấu hình Chính sách (Chỉ số Trần)")
max_dti_allowed = st.sidebar.slider("Tỷ lệ DTI tối đa cho phép (%)", 30, 80, 55, step=5)
max_ltv_allowed = st.sidebar.slider("Tỷ lệ LTV tối đa cho phép (%)", 50, 100, 70, step=5)
st.sidebar.info(f"Hệ thống sẽ tự động cảnh báo hoặc từ chối nếu DTI > {max_dti_allowed}% hoặc LTV > {max_ltv_allowed}%")

# 3. GIAO DIỆN NHẬP LIỆU CHÍNH (Layout chia làm 2 Cột)
col_input, col_result = st.columns([1.2, 1])

with col_input:
    st.subheader("📋 Nhập thông tin khách hàng & Khoản vay")
    
    # Chia thông tin thành các Tab cho gọn gàng, chuyên nghiệp
    tab1, tab2, tab3 = st.tabs(["💵 Khoản vay & TSĐB", "💼 Tài chính cá nhân", "📊 Lịch sử CIC"])
    
    with tab1:
        loan_amount = st.number_input("Số tiền đề nghị vay (VNĐ)", min_value=0, value=500000000, step=10000000, format="%d")
        loan_term_years = st.slider("Thời gian vay (Năm)", 1, 25, 10)
        interest_rate = st.number_input("Lãi suất cho vay (%/năm)", min_value=0.0, max_value=30.0, value=8.5, step=0.1)
        
        st.markdown("---")
        has_collateral = st.checkbox("Có tài sản đảm bảo (Vay thế chấp)", value=True)
        if has_collateral:
            asset_value = st.number_input("Giá trị tài sản đảm bảo (VNĐ)", min_value=1, value=800000000, step=10000000, format="%d")
        else:
            asset_value = 0

    with tab2:
        monthly_income = st.number_input("Thu nhập ròng hàng tháng (VNĐ)", min_value=0, value=30000000, step=1000000, format="%d")
        dependents = st.number_input("Số người phụ thuộc", min_value=0, max_value=10, value=1, step=1)
        old_debt_payment = st.number_input("Gốc lãi khoản vay cũ phải trả hàng tháng (VNĐ)", min_value=0, value=2000000, step=500000, format="%d")

    with tab3:
        cic_group = st.selectbox(
            "Nhóm nợ CIC hiện tại",
            options=["Nhóm 1 (Nợ đủ tiêu chuẩn)", "Nhóm 2 (Nợ cần chú ý)", "Nhóm 3 (Nợ dưới tiêu chuẩn)", "Nhóm 4 (Nợ nghi ngờ)", "Nhóm 5 (Nợ có khả năng mất vốn)"]
        )

# 4. BỘ MÁY TÍNH TOÁN LOGIC (BACKEND)
# Đổi thời gian vay sang tháng
loan_term_months = loan_term_years * 12
# Lãi suất tháng
monthly_rate = (interest_rate / 100) / 12

# Tính gốc lãi định kỳ khoản vay mới (EMI) theo phương pháp niên kim
if monthly_rate > 0:
    emi_new = loan_amount * (monthly_rate * (1 + monthly_rate)**loan_term_months) / ((1 + monthly_rate)**loan_term_months - 1)
else:
    emi_new = loan_amount / loan_term_months

# Tổng nghĩa vụ nợ hàng tháng
total_monthly_debt = emi_new + old_debt_payment

# Tính tỷ lệ DTI
dti = (total_monthly_debt / monthly_income) * 100 if monthly_income > 0 else 100

# Tính tỷ lệ LTV
ltv = (loan_amount / asset_value) * 100 if asset_value > 0 else 0

# Tính chi phí sinh hoạt ước tính (Giả định: 4 triệu/chính + 2 triệu/người phụ thuộc)
living_cost = 4000000 + (dependents * 2000000)
# Thu nhập tích lũy còn lại
free_cash_flow = monthly_income - total_monthly_debt - living_cost

# 5. ĐÁNH GIÁ VÀ TRẢ KẾT QUẢ (UI CỘT PHẢI)
with col_result:
    st.subheader("📊 Kết quả thẩm định tự động")
    
    # Hiển thị các chỉ số cốt lõi trước
    metrics_col1, metrics_col2 = st.columns(2)
    with metrics_col1:
        st.metric(label="Tỷ lệ DTI thực tế", value=f"{dti:.2f}%", delta=f"{max_dti_allowed - dti:.1f}% an toàn" if dti <= max_dti_allowed else f"Vượt ngưỡng {dti - max_dti_allowed:.1f}%", delta_color="normal" if dti <= max_dti_allowed else "inverse")
    with metrics_col2:
        if has_collateral:
            st.metric(label="Tỷ lệ LTV thực tế", value=f"{ltv:.2f}%", delta=f"{max_ltv_allowed - ltv:.1f}% an toàn" if ltv <= max_ltv_allowed else f"Vượt ngưỡng {ltv - max_ltv_allowed:.1f}%", delta_color="normal" if ltv <= max_ltv_allowed else "inverse")
        else:
            st.metric(label="Tỷ lệ LTV", value="N/A (Vay tín chấp)")

    st.write(f"**Gốc lãi khoản mới hàng tháng (EMI):** {emi_new:,.0f} VNĐ")
    st.write(f"**Dòng tiền dư hàng tháng (Free Cash Flow):** {free_cash_flow:,.0f} VNĐ")
    
    st.markdown("---")
    st.write("### 🚨 Quyết định hệ thống:")
    
    # LOGIC HARD GATES (BỘ LỌC CHẶN)
    if "Nhóm 3" in cic_group or "Nhóm 4" in cic_group or "Nhóm 5" in cic_group:
        st.error("❌ TỪ CHỐI KHỎAN VAY")
        st.warning("Lý do: Khách hàng có lịch sử nợ xấu trên hệ thống CIC (Nhóm 3-5).")
        
    elif dti > max_dti_allowed:
        st.error("❌ TỪ CHỐI KHỎAN VAY")
        st.warning(f"Lý do: Tỷ lệ nợ trên thu nhập (DTI) vượt mức trần cho phép ({max_dti_allowed}%). Khách hàng không đủ khả năng cân đối tài chính.")
        st.info("💡 **Gợi ý giảm rủi ro:** Giảm số tiền vay hoặc kéo dài thời gian vay để giảm EMI hàng tháng.")
        
    elif has_collateral and ltv > max_ltv_allowed:
        st.error("❌ TỪ CHỐI KHỎAN VAY")
        st.warning(f"Lý do: Giá trị tài sản đảm bảo không đủ đáp ứng tỷ lệ LTV trần ({max_ltv_allowed}%).")
        
    elif free_cash_flow < 0:
        st.warning("⚠️ CẦN THẨM ĐỊNH LẠI CHI TIẾT")
        st.info("Lý do: DTI đạt chuẩn nhưng Thu nhập ròng còn lại sau khi trừ chi phí sinh hoạt bị âm. Khách hàng dễ gặp áp lực tài chính thực tế.")
        
    else:
        st.success("✅ PHÊ DUYỆT KHỎAN VAY (APPROVED)")
        if "Nhóm 2" in cic_group:
            st.warning("⚠️ Lưu ý: Khách hàng từng có nợ nhóm 2 (Cần chú ý), áp dụng giám sát sau giải ngân chặt chẽ.")
        st.balloons()

    # Bảng chi tiết tóm tắt dữ liệu
    with st.expander("🔍 Xem bảng tóm tắt chỉ số"):
        st.table({
            "Chỉ số": ["Số tiền đề xuất", "Gốc lãi vay mới/tháng", "Tổng nghĩa vụ nợ/tháng", "Chi phí sinh hoạt ước tính", "Dòng tiền còn lại"],
            "Giá trị (VNĐ)": [f"{loan_amount:,.0f}", f"{emi_new:,.0f}", f"{total_monthly_debt:,.0f}", f"{living_cost:,.0f}", f"{free_cash_flow:,.0f}"]
        })
