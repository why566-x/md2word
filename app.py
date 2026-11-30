import math
import os
import random
import shutil
import subprocess
import tempfile

import streamlit as st
import sympy as sp

x = sp.symbols("x")


def generate_questions(n, q_type="mixed"):
    """依據題型生成因式分解題目與解答。"""
    items = []
    while len(items) < n:
        # 決定此題是否為「二次項係數為 1」
        if q_type == "monic":
            is_monic = True
        elif q_type == "non_monic":
            is_monic = False
        else:
            is_monic = random.choice([True, False])

        if is_monic:
            # 基礎題型：(x + b1)(x + b2)，二次項係數為 1
            b1, b2 = random.randint(-9, 9), random.randint(-9, 9)
            expr = sp.expand((x + b1) * (x + b2))
        else:
            # 進階題型：(a1*x + b1)(a2*x + b2)，二次項係數 a1*a2 > 1
            a1 = random.randint(1, 5)
            a2 = random.randint(1, 5)
            # 確保乘積不為 1（即二次項係數不為 1）
            if a1 * a2 == 1:
                a1 = random.randint(2, 5)

            b1 = random.randint(-9, 9)
            b2 = random.randint(-9, 9)

            # 確保每個一次因式內部互質（gcd = 1），避免出現可先提公因式的題目（如 2x + 4）
            if math.gcd(a1, abs(b1)) != 1 or math.gcd(a2, abs(b2)) != 1:
                continue

            expr = sp.expand((a1 * x + b1) * (a2 * x + b2))

        items.append((sp.latex(expr), sp.latex(sp.factor(expr))))
    return items


def build_markdown(items):
    q = "\n".join(f"{i}. 因式分解 ${e}$" for i, (e, _) in enumerate(items, 1))
    a = "\n".join(f"{i}. ${f}$" for i, (_, f) in enumerate(items, 1))
    return f"# 因式分解練習\n\n{q}\n\n# 參考答案\n\n{a}\n"


def markdown_to_docx(md_text):
    """寫入暫存檔 → 呼叫 Pandoc → 讀回 docx 位元組。"""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "exam.md")
        out = os.path.join(tmp, "exam.docx")
        with open(src, "w", encoding="utf-8") as f:
            f.write(md_text)
        subprocess.run(["pandoc", src, "-o", out], check=True)
        with open(out, "rb") as f:
            return f.read()


st.set_page_config(page_title="數學出題與 Markdown 轉 Word 工具", layout="wide")
st.title("因式分解出題機 & Markdown 轉 Word 工具")

if shutil.which("pandoc") is None:
    st.error("伺服器找不到 Pandoc，請確認 packages.txt 已設定。")
    st.stop()

# 使用分頁切換「自動出題」與「自訂 Markdown 轉 Word」
tab1, tab2 = st.tabs(["📝 因式分解自動出題", "🔄 自訂 Markdown 轉 Word"])

# --- 分頁 1：因式分解出題機 ---
with tab1:
    col_opt1, col_opt2 = st.columns([2, 1])
    with col_opt1:
        q_type_label = st.selectbox(
            "選擇題型難度",
            options=[
                "混合出題（包含係數為 1 與不為 1）",
                "進階：二次項係數不為 1（如 2x² + 5x + 3）",
                "基礎：二次項係數為 1（如 x² + 5x + 6）",
            ],
        )
    with col_opt2:
        n = st.slider("題數", 5, 50, 10)

    # 對應選項代碼
    type_map = {
        "混合出題（包含係數為 1 與不為 1）": "mixed",
        "進階：二次項係數不為 1（如 2x² + 5x + 3）": "non_monic",
        "基礎：二次項係數為 1（如 x² + 5x + 6）": "monic",
    }

    if st.button("產生題目", type="primary"):
        st.session_state.md = build_markdown(
            generate_questions(n, q_type=type_map[q_type_label])
        )

    if "md" in st.session_state:
        md = st.session_state.md
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Markdown 原始碼")
            st.code(md, language="markdown")
        with col2:
            st.subheader("預覽")
            st.markdown(md)

        st.download_button(
            "⬇️ 下載 Word 試卷（公式可編輯）",
            data=markdown_to_docx(md),
            file_name="exam.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

# --- 分頁 2：自訂 Markdown 轉 Word 功能 ---
with tab2:
    st.caption(
        "支援貼上純文字或上傳 `.md` 檔，內含的 LaTeX 數學公式（`$x^2$`）會自動轉為 Word 原生可編輯公式。"
    )

    uploaded_file = st.file_uploader(
        "選擇或拖曳 Markdown 檔案（選填）", type=["md", "txt"]
    )

    default_sample = "# 隨堂測驗\n\n1. 計算 $\\frac{1}{2} + \\frac{1}{3}$ 的值。\n2. 解一元二次方程式 $2x^2 - 5x + 2 = 0$。"
    if uploaded_file is not None:
        initial_text = uploaded_file.read().decode("utf-8")
    else:
        initial_text = st.session_state.get("custom_md_input", default_sample)

    custom_md = st.text_area(
        "在此輸入或編輯 Markdown 內容：",
        value=initial_text,
        height=260,
        key="custom_md_input",
    )

    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("即時預覽")
        if custom_md.strip():
            st.markdown(custom_md)
        else:
            st.info("請在上方輸入內容以查看預覽。")

    with col_right:
        st.subheader("匯出設定")
        file_name = st.text_input("輸出檔名（不需加 .docx）", value="custom_document")

        if st.button(
            "轉換並準備下載 Word", type="primary", disabled=not custom_md.strip()
        ):
            try:
                docx_bytes = markdown_to_docx(custom_md)
                st.session_state.converted_docx = docx_bytes
                st.session_state.converted_name = (
                    f"{file_name.strip() or 'document'}.docx"
                )
                st.success("✅ 轉換成功！請點擊下方按鈕下載。")
            except subprocess.CalledProcessError as e:
                st.error(f"Pandoc 轉換失敗，請檢查語法是否正確：{e}")

        if "converted_docx" in st.session_state:
            st.download_button(
                label="⬇️ 下載轉換後的 Word 檔（.docx）",
                data=st.session_state.converted_docx,
                file_name=st.session_state.converted_name,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )