import streamlit as st
import streamlit.components.v1 as components
import random
import time
import os
import base64
from pathlib import Path

# 頁面配置
st.set_page_config(
    page_title="乘除小達人",
    page_icon="🎮",
    layout="centered",
    initial_sidebar_state="collapsed"  # 隱藏側邊欄
)

# 自訂 CSS 樣式
st.markdown("""
    <style>
    /* 隱藏 Streamlit 的設定選單和頁尾 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* 主標題樣式 */
    .main-title {
        font-size: 3.5rem;
        font-weight: bold;
        text-align: center;
        color: #FF6B6B;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* 題目顯示樣式 */
    .question {
        font-size: 5rem;
        font-weight: bold;
        text-align: center;
        color: #4ECDC4;
        margin: 2rem 0;
        padding: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 20px;
        color: white;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
    }
    
    /* 按鈕容器 - 使用更強的選擇器 */
    .stButton > button {
        font-size: 2.5rem !important;
        padding: 1.5rem 2rem !important;
        border-radius: 15px !important;
        font-weight: bold !important;
        width: 100% !important;
        margin: 0.5rem 0 !important;
        min-height: 80px !important;
        height: auto !important;
        line-height: 1.2 !important;
        transition: all 0.3s;
    }
    
    /* 確保按鈕內的文字也使用正確大小 */
    .stButton > button > div {
        font-size: 2.5rem !important;
        font-weight: bold !important;
    }
    
    .stButton > button p {
        font-size: 2.5rem !important;
        font-weight: bold !important;
        margin: 0 !important;
    }
    
    /* 開始按鈕特殊樣式 */
    .start-button button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-size: 2rem;
        padding: 1.5rem 3rem;
    }
    
    /* 計時器樣式 */
    .timer {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #FF6B6B;
        margin: 1rem 0;
    }
    
    /* 題號顯示 */
    .question-number {
        font-size: 1.5rem;
        text-align: center;
        color: #666;
        margin-bottom: 1rem;
    }
    
    /* 成績顯示 */
    .score {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin: 2rem 0;
    }
    
    /* 反饋訊息 */
    .feedback {
        font-size: 2rem;
        font-weight: bold;
        text-align: center;
        padding: 1.5rem;
        border-radius: 15px;
        margin: 2rem 0;
        animation: fadeIn 0.5s;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: scale(0.9); }
        to { opacity: 1; transform: scale(1); }
    }
    
    .correct {
        background-color: #d4edda;
        color: #155724;
        border: 3px solid #28a745;
    }
    
    .wrong {
        background-color: #f8d7da;
        color: #721c24;
        border: 3px solid #dc3545;
    }
    </style>
""", unsafe_allow_html=True)

# 初始化 session state
if 'game_state' not in st.session_state:
    st.session_state.game_state = 'start'  # start, playing, finished
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'score' not in st.session_state:
    st.session_state.score = 0
if 'questions' not in st.session_state:
    st.session_state.questions = []
if 'start_time' not in st.session_state:
    st.session_state.start_time = None
if 'feedback' not in st.session_state:
    st.session_state.feedback = None
if 'show_feedback' not in st.session_state:
    st.session_state.show_feedback = False
if 'feedback_time' not in st.session_state:
    st.session_state.feedback_time = None
if 'selected_answer' not in st.session_state:
    st.session_state.selected_answer = None

# 遊戲設定
TOTAL_QUESTIONS = 10
TIME_PER_QUESTION = 5  # 秒

def generate_questions(num_questions=10):
    """生成題目"""
    questions = []
    for _ in range(num_questions):
        # 生成乘法題目（九九乘法表範圍）
        num1 = random.randint(2, 9)
        num2 = random.randint(2, 9)
        correct_answer = num1 * num2
        
        # 生成迷惑選項
        options = [correct_answer]
        while len(options) < 3:
            # 生成相近但不同的答案
            offset = random.choice([-2, -1, 1, 2, 3, -3])
            wrong_answer = correct_answer + offset
            if wrong_answer > 0 and wrong_answer not in options:
                options.append(wrong_answer)
        
        random.shuffle(options)
        
        questions.append({
            'num1': num1,
            'num2': num2,
            'correct_answer': correct_answer,
            'options': options
        })
    
    return questions

def play_sound(sound_type):
    """播放音效（如果檔案存在）"""
    sound_files = {
        'correct': 'sounds/correct.mp3',
        'wrong': 'sounds/wrong.mp3',
        'celebrate': 'sounds/celebrate.mp3'
    }
    
    sound_path = sound_files.get(sound_type)
    if sound_path and os.path.exists(sound_path):
        # 讀取音效檔案並轉換為 base64
        with open(sound_path, 'rb') as audio_file:
            audio_bytes = audio_file.read()
            audio_base64 = base64.b64encode(audio_bytes).decode()
        
        # 生成唯一標識確保每次 HTML 內容都不同
        unique_id = f"{sound_type}_{int(time.time() * 1000000)}"
        
        # 使用 components.html 播放音效，添加唯一註釋確保內容不同
        audio_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="UTF-8">
            </head>
            <body>
                <!-- Unique ID: {unique_id} -->
                <audio id="audio_{unique_id}" autoplay>
                    <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                </audio>
                <script>
                    var audio = document.getElementById('audio_{unique_id}');
                    audio.volume = 1.0;
                    audio.play().then(function() {{
                        console.log('Sound played: {sound_type} at {unique_id}');
                    }}).catch(function(error) {{
                        console.error('Sound play failed:', error);
                    }});
                </script>
            </body>
            </html>
        """
        # 不使用 key 參數，靠 HTML 內容的差異來強制重新創建
        components.html(audio_html, height=0, width=0)

def start_game():
    """開始遊戲"""
    st.session_state.game_state = 'playing'
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.questions = generate_questions(TOTAL_QUESTIONS)
    st.session_state.start_time = time.time()
    st.session_state.feedback = None
    st.session_state.show_feedback = False
    st.session_state.feedback_time = None
    st.session_state.selected_answer = None
    st.rerun()

def answer_question(selected_answer):
    """處理答案"""
    current_q = st.session_state.questions[st.session_state.current_question]
    correct = selected_answer == current_q['correct_answer']
    
    # 記錄用戶選擇的答案
    st.session_state.selected_answer = selected_answer
    
    if correct:
        st.session_state.score += 1
        st.session_state.feedback = ('correct', '答對了！🎉')
        play_sound('correct')
    else:
        st.session_state.feedback = ('wrong', f'答錯了！正確答案是 {current_q["correct_answer"]}')
        play_sound('wrong')
    
    # 設定顯示反饋
    st.session_state.show_feedback = True
    st.session_state.feedback_time = time.time()
    
    # 移到下一題或結束
    st.session_state.current_question += 1
    st.session_state.start_time = None  # 暫停計時，等反饋顯示完
    
    if st.session_state.current_question >= TOTAL_QUESTIONS:
        st.session_state.game_state = 'finished'
    
    st.rerun()

def check_timeout():
    """檢查是否超時"""
    if st.session_state.game_state == 'playing' and st.session_state.start_time:
        elapsed = time.time() - st.session_state.start_time
        if elapsed >= TIME_PER_QUESTION:
            # 超時，自動跳到下一題
            current_q = st.session_state.questions[st.session_state.current_question]
            st.session_state.feedback = ('wrong', f'時間到！正確答案是 {current_q["correct_answer"]}')
            play_sound('wrong')
            
            # 設定顯示反饋
            st.session_state.show_feedback = True
            st.session_state.feedback_time = time.time()
            
            st.session_state.current_question += 1
            st.session_state.start_time = None
            
            if st.session_state.current_question >= TOTAL_QUESTIONS:
                st.session_state.game_state = 'finished'
            
            st.rerun()

def check_feedback_timeout():
    """檢查反饋是否顯示完畢（1.5秒後開始下一題）"""
    if st.session_state.show_feedback and st.session_state.feedback_time:
        elapsed = time.time() - st.session_state.feedback_time
        if elapsed >= 1.5:  # 顯示 1.5 秒
            st.session_state.show_feedback = False
            st.session_state.feedback = None
            st.session_state.feedback_time = None
            st.session_state.selected_answer = None
            st.session_state.start_time = time.time()  # 重新開始計時
            st.rerun()

# ===== 主程式介面 =====

# 開始畫面
if st.session_state.game_state == 'start':
    st.markdown('<div class="main-title">🎮 乘除小達人 🎮</div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div style="text-align: center; font-size: 1.3rem; margin: 2rem 0;">
            <p>🎯 <strong>10 題</strong>乘法挑戰</p>
            <p>⏱️ 每題 <strong>5 秒</strong>時間限制</p>
            <p>🎵 答對叮咚，答錯逼逼</p>
            <p>🎉 全對就有撒花驚喜！</p>
        </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 開始遊戲", key="start", use_container_width=True):
            start_game()

# 遊戲進行中
elif st.session_state.game_state == 'playing':
    current_q_index = st.session_state.current_question
    current_q = st.session_state.questions[current_q_index]
    
    # 如果正在顯示反饋
    if st.session_state.show_feedback:
        check_feedback_timeout()
        
        prev_q = st.session_state.questions[current_q_index - 1]
        
        # 1. 顯示題號
        st.markdown(f'<div class="question-number">第 {current_q_index} / {TOTAL_QUESTIONS} 題</div>', 
                    unsafe_allow_html=True)
        
        # 2. 顯示反饋訊息（在倒數計時器的位置）
        if st.session_state.feedback:
            feedback_type, feedback_msg = st.session_state.feedback
            if feedback_type == 'correct':
                st.markdown("""
                    <div style="
                        font-size: 2.5rem;
                        text-align: center;
                        margin: 1rem 0;
                        color: #28a745;
                        font-weight: bold;
                    ">🎉 答對了！🎉</div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div style="
                        font-size: 2rem;
                        text-align: center;
                        margin: 1rem 0;
                        color: #e91e63;
                        font-weight: bold;
                    ">😂 {feedback_msg}</div>
                """, unsafe_allow_html=True)
        
        # 空白進度條位置（保持版面一致）
        st.markdown('<div style="height: 8px; margin: 0.5rem 0;"></div>', unsafe_allow_html=True)
        
        # 3. 顯示題目和正確答案
        st.markdown(f'<div class="question">{prev_q["num1"]} × {prev_q["num2"]} = {prev_q["correct_answer"]}</div>', 
                    unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # 3. 顯示三個選項，標示用戶選擇和正確答案（與答題按鈕樣式一致）
        col1, col2, col3 = st.columns(3)
        for i, (col, option) in enumerate(zip([col1, col2, col3], prev_q['options'])):
            with col:
                is_correct_answer = (option == prev_q['correct_answer'])
                is_user_selected = (option == st.session_state.selected_answer)
                
                if is_user_selected and is_correct_answer:
                    # 用戶選對了 - 綠色邊框
                    st.markdown(f"""
                        <div style="
                            border: 4px solid #28a745;
                            background-color: #28a745;
                            color: white;
                            padding: 1.5rem 2rem;
                            border-radius: 15px;
                            font-size: 2.5rem;
                            font-weight: bold;
                            text-align: center;
                            margin: 0.5rem 0;
                            width: 100%;
                            min-height: 80px;
                            line-height: 1.2;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                        ">{option}</div>
                    """, unsafe_allow_html=True)
                elif is_user_selected and not is_correct_answer:
                    # 用戶選錯了 - 粉紅色邊框
                    st.markdown(f"""
                        <div style="
                            border: 4px solid #e91e63;
                            background-color: #e91e63;
                            color: white;
                            padding: 1.5rem 2rem;
                            border-radius: 15px;
                            font-size: 2.5rem;
                            font-weight: bold;
                            text-align: center;
                            margin: 0.5rem 0;
                            width: 100%;
                            min-height: 80px;
                            line-height: 1.2;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                        ">{option}</div>
                    """, unsafe_allow_html=True)
                elif is_correct_answer:
                    # 正確答案（用戶沒選） - 綠色邊框
                    st.markdown(f"""
                        <div style="
                            border: 4px solid #28a745;
                            background-color: #28a745;
                            color: white;
                            padding: 1.5rem 2rem;
                            border-radius: 15px;
                            font-size: 2.5rem;
                            font-weight: bold;
                            text-align: center;
                            margin: 0.5rem 0;
                            width: 100%;
                            min-height: 80px;
                            line-height: 1.2;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                        ">{option}</div>
                    """, unsafe_allow_html=True)
                else:
                    # 其他選項 - 與答題時按鈕相同的樣式
                    st.markdown(f"""
                        <div style="
                            border: 1px solid rgb(49, 51, 63);
                            background-color: rgb(38, 39, 48);
                            color: rgb(250, 250, 250);
                            padding: 1.5rem 2rem;
                            border-radius: 15px;
                            font-size: 2.5rem;
                            font-weight: bold;
                            text-align: center;
                            margin: 0.5rem 0;
                            width: 100%;
                            min-height: 80px;
                            line-height: 1.2;
                            display: flex;
                            align-items: center;
                            justify-content: center;
                        ">{option}</div>
                    """, unsafe_allow_html=True)
        
        time.sleep(0.1)
        st.rerun()
    
    else:
        # 正常答題流程
        # 檢查超時
        check_timeout()
        
        # 顯示題號
        st.markdown(f'<div class="question-number">第 {current_q_index + 1} / {TOTAL_QUESTIONS} 題</div>', 
                    unsafe_allow_html=True)
        
        # 顯示倒數計時器
        if st.session_state.start_time:
            elapsed = time.time() - st.session_state.start_time
            remaining = max(0, TIME_PER_QUESTION - elapsed)
            st.markdown(f'<div class="timer">⏱️ {remaining:.1f} 秒</div>', unsafe_allow_html=True)
            
            # 進度條
            progress = min(1.0, elapsed / TIME_PER_QUESTION)
            st.progress(progress)
        
        # 顯示題目
        st.markdown(f'<div class="question">{current_q["num1"]} × {current_q["num2"]} = ?</div>', 
                    unsafe_allow_html=True)
        
        # 顯示答案選項
        st.markdown("<br>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        for i, (col, option) in enumerate(zip([col1, col2, col3], current_q['options'])):
            with col:
                if st.button(str(option), key=f"option_{i}", use_container_width=True):
                    answer_question(option)
        
        # 自動重新整理以更新計時器
        time.sleep(0.1)
        st.rerun()

# 遊戲結束
elif st.session_state.game_state == 'finished':
    st.markdown('<div class="main-title">🎊 遊戲結束 🎊</div>', unsafe_allow_html=True)
    
    # 顯示成績
    score = st.session_state.score
    total = TOTAL_QUESTIONS
    percentage = (score / total) * 100
    
    st.markdown(f'<div class="score">你答對了 {score} / {total} 題</div>', unsafe_allow_html=True)
    
    # 根據成績顯示不同訊息
    if score == total:
        st.balloons()
        st.markdown("""
            <div style="text-align: center; font-size: 2rem; margin: 2rem 0;">
                <p>🎉🎉🎉 太厲害了！全部答對！🎉🎉🎉</p>
                <p>🌟 你是數學小天才！🌟</p>
            </div>
        """, unsafe_allow_html=True)
        play_sound('celebrate')
        
        # 使用 streamlit-extras 的 confetti（如果有安裝）
        try:
            from streamlit_extras.let_it_rain import rain
            rain(
                emoji="🎉",
                font_size=54,
                falling_speed=5,
                animation_length=2,
            )
        except:
            pass
    
    elif score >= total * 0.7:
        st.markdown("""
            <div style="text-align: center; font-size: 2rem; margin: 2rem 0;">
                <p>👍 做得很好！繼續加油！</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
            <div style="text-align: center; font-size: 2rem; margin: 2rem 0;">
                <p>💪 繼續練習，你會更棒的！</p>
            </div>
        """, unsafe_allow_html=True)
    
    # 進度條顯示成績
    st.progress(percentage / 100)
    
    # 再玩一次按鈕
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔄 再玩一次", key="restart", use_container_width=True):
            st.session_state.game_state = 'start'
            st.rerun()
