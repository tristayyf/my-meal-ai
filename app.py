import streamlit as st
import google.generativeai as genai
from PIL import Image

# 1. 页面基础配置与马卡龙色系注入
st.set_page_config(page_title="心食记", layout="wide")

st.markdown("""
    <style>
    .stApp { background-color: #FFF9F5; }
    .status-bar {
        background-color: #FFFFFF;
        padding: 10px 20px;
        border-radius: 30px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin-bottom: 30px;
    }
    .tag {
        background-color: #E0F7FA;
        color: #00838F;
        padding: 5px 15px;
        border-radius: 20px;
        font-weight: bold;
    }
    /* 按钮颜色定制 */
    .stButton>button {
        background-color: #FFD1DC !important;
        border-radius: 20px !important;
        border: none !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 2. 初始化个人背景 (Session State)
if 'user_data' not in st.session_state:
    st.session_state.user_data = {
        'age': 30,
        'gender': '女生',
        'goal': '保持健康',
        'allergy': '无'
    }

# 状态标签映射逻辑
goal_to_tag = {
    '保持健康': '👤 追求健康ING',
    '减脂瘦身': '👤 轻盈行动中',
    '增肌塑形': '👤 力量生长期',
    '改善心情': '👤 悦己计划里'
}

# 3. 顶部状态栏实现
with st.container():
    col_status, col_setting = st.columns([0.9, 0.1])
    with col_status:
        current_tag = goal_to_tag.get(st.session_state.user_data['goal'], '👤 探索中')
        st.markdown(f'<div class="status-bar"><span class="tag">{current_tag}</span></div>', unsafe_allow_html=True)
    with col_setting:
        # 使用 Popover 按钮实现设置图标逻辑
        with st.popover("⚙️"):
            st.write("### 个人偏好设置")
            ud = st.session_state.user_data
            goal_options = list(goal_to_tag.keys())
            gender_options = ["女生", "男生", "其他"]
            new_age = st.number_input("年龄", value=ud['age'])
            new_gender = st.selectbox("性别", gender_options, index=gender_options.index(ud['gender']) if ud['gender'] in gender_options else 0)
            new_goal = st.selectbox("当前目标", goal_options, index=goal_options.index(ud['goal']) if ud['goal'] in goal_options else 0)
            new_allergy = st.text_input("忌口偏好", value=ud['allergy'])

            if st.button("保存设置"):
                st.session_state.user_data.update({
                    'age': new_age, 'gender': new_gender, 'goal': new_goal, 'allergy': new_allergy
                })
                st.rerun()

# 4. 主界面展示
st.markdown("<h1 style='text-align: center; color: #FFB7B2;'>私人 营养管家</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #9E9E9E;'>YOUR PERSONAL NUTRITION BUTLER</p>", unsafe_allow_html=True)

# 上传与识别区域
uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png"])

if uploaded_file:
    image = Image.open(uploaded_file)
    st.image(image, width=400)

    if st.button("✨ 开始温情分析"):
        # 配置 API (请在这里填入你的 API Key，或使用环境变量 GOOGLE_API_KEY)
        api_key = st.secrets.get("GOOGLE_API_KEY") or "在此处填入你的API_KEY"
        if api_key == "在此处填入你的API_KEY":
            st.warning("请先在代码中填入 Google Gemini API Key，或在 Streamlit 云上配置 GOOGLE_API_KEY 密钥。")
        else:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')

            # 组装 Prompt
            user_context = st.session_state.user_data
            prompt = f"""
            你是一位温柔的营养管家。用户目前状态：{goal_to_tag.get(user_context['goal'], user_context['goal'])}，性别{user_context['gender']}，忌口：{user_context['allergy']}。
            请分析这张图片：
            1. 用 Markdown 表格列出食材热量和营养素。
            2. 结合用户目标给出鼓励性的建议。
            3. 严禁输出 JSON。
            """

            with st.spinner('正在为你观察餐食的色彩...'):
                response = model.generate_content([prompt, image])
                st.markdown("---")
                st.markdown(response.text)

# 自由提问对话框（可在此扩展：将用户输入与历史记录发送给 Gemini 进行多轮对话）
user_message = st.chat_input("关于这顿饭，还有什么想问管家的吗？")
if user_message:
    st.info(f"你问：{user_message}（多轮对话功能可在此接入 Gemini）")
