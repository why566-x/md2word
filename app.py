import os
import random
import shutil
import subprocess
import tempfile

import streamlit as st
import sympy as sp

x = sp.symbols("x")


def format_radical_solution_a_not_one(a, h, k):
    """
    由 a(x - h)^2 = k 推導解：
    (x - h)^2 = k / a  =>  x = h ± sqrt(k / a)
    透過 SymPy 化簡根式並轉為 LaTeX。
    """
    sol_expr = sp.sqrt(sp.Rational(k, a))
    rad_tex = sp.latex(sol_expr)
    if h == 0:
        return f"x = \\pm {rad_tex}"
    return f"x = {h} \\pm {rad_tex}"


def format_rational_root(num, den):
    """將有理數根 num/den 化簡後轉為 LaTeX。"""
    val = sp.Rational(num, den)
    return sp.latex(val)


def generate_mixed_questions(n, allow_leading_coeff_not_one=True):
    """產生混合題型：相異根、重根、根式解、無實數解（可含二次項係數 a != 1）。"""
    items = []
    leading_choices = [2, 3, 4, 5, -2, -3] if allow_leading_coeff_not_one else [1]

    for _ in range(n):
        q_type = random.choice(["distinct_root", "double_root", "radical", "no_real_root"])
        a = random.choice(leading_choices)

        if q_type == "distinct_root":
            # 1. 兩個相異根（搭配 a != 1 時，可用 (p*x - u)*(q*x - v) 產生整數或分數根）
            if a != 1 and random.random() < 0.65:
                # 拆成兩個一次因式相乘，確保展開後首項係數為非零整數
                p = random.choice([2, 3, 4])
                q = random.choice([1, 2, 3])
                if random.random() < 0.5:
                    p = -p
                u = random.randint(-6, 6)
                v = random.randint(-6, 6)
                # 避免兩根相同變成重根
                while sp.Rational(u, p) == sp.Rational(v, q):
                    v = random.randint(-6, 6)

                expr = sp.expand((p * x - u) * (q * x - v))
                eq_latex = f"{sp.latex(expr)} = 0"
                r_a = sp.Rational(u, p)
                r_b = sp.Rational(v, q)
                small, large = sorted([r_a, r_b])
                ans_latex = f"x = {sp.latex(small)} \\text{{ 或 }} x = {sp.latex(large)}"
            else:
                r1, r2 = random.sample(range(-8, 9), 2)
                expr = sp.expand(a * (x - r1) * (x - r2))
                eq_latex = f"{sp.latex(expr)} = 0"
                small, large = sorted([r1, r2])
                ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"

        elif q_type == "double_root":
            # 2. 重根：a(x - h)^2 = 0 或 (p*x - u)^2 = 0
            if a != 1 and random.random() < 0.6:
                p = random.choice([2, 3, 4, -2, -3])
                u = random.randint(-6, 6)
                # 確保 u/p 不為 0 時能呈現分數或整數重根
                while u == 0:
                    u = random.randint(-6, 6)
                expr = sp.expand((p * x - u) ** 2)
                eq_latex = f"{sp.latex(expr)} = 0"
                root_tex = sp.latex(sp.Rational(u, p))
                ans_latex = f"x = {root_tex} \\text{{（重根）}}"
            else:
                r = random.randint(-8, 8)
                expr = sp.expand(a * (x - r) ** 2)
                eq_latex = f"{sp.latex(expr)} = 0"
                ans_latex = f"x = {r} \\text{{（重根）}}"

        elif q_type == "radical":
            # 3. 帶有根式：由 a(x - h)^2 - k = 0 展開，避免化簡後變成有理數
            h = random.randint(-5, 5)
            non_squares = [2, 3, 5, 6, 7, 10]
            k = random.choice(non_squares)
            # 若 a 為完全平方數（如 4），k 選非完全平方數即可保證含根式；
            # 若 a 非完全平方數（如 2, 3），k 選完全平方數或非完全平方數皆可，這裡挑讓 k/a 非平方數的組合
            if a in [4, -4]:
                pass
            elif abs(a) in [2, 3, 5]:
                k = random.choice([1, 2, 3, 5, 6, 7])
                if sp.sqrt(sp.Rational(k, abs(a))).is_rational:
                    k = 7

            expr = sp.expand(a * (x - h) ** 2 - k)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = format_radical_solution_a_not_one(a, h, abs(k))

        else:
            # 4. 無實數解：a(x - h)^2 + m = 0，令 a > 0 且 m > 0（若 a < 0 則改為 a(x - h)^2 - m = 0）
            h = random.randint(-5, 5)
            m = random.randint(1, 9)
            if a > 0:
                expr = sp.expand(a * (x - h) ** 2 + m)
            else:
                expr = sp.expand(a * (x - h) ** 2 - m)
            eq_latex = f"{sp.latex(expr)} = 0"
            ans_latex = "\\text{無實數解（無解）}"

        items.append((eq_latex, ans_latex))
    return items


def generate_basic_questions(n, allow_leading_coeff_not_one=True):
    """產生基本整數/有理數根題目（可選擇是否含二次項係數 a != 1）。"""
    items = []
    leading_choices = [2, 3, 4, 5, -2, -3] if allow_leading_coeff_not_one else [1]

    for _ in range(n):
        a = random.choice(leading_choices)
        if a != 1 and random.random() < 0.65:
            p = random.choice([2, 3, 4, -2, -3])
            q = random.choice([1, 2, 3])
            u = random.randint(-6, 6)
            v = random.randint(-6, 6)
            expr = sp.expand((p * x - u) * (q * x - v))
            eq_latex = f"{sp.latex(expr)} = 0"

            r1 = sp.Rational(u, p)
            r2 = sp.Rational(v, q)
            if r1 == r2:
                ans_latex = f"x = {sp.latex(r1)} \\text{{（重根）}}"
            else:
                small, large = sorted([r1, r2])
                ans_latex = f"x = {sp.latex(small)} \\text{{ 或 }} x = {sp.latex(large)}"
        else:
            r1, r2 = random.randint(-9, 9), random.randint(-9, 9)
            expr = sp.expand(a * (x - r1) * (x - r2))
            eq_latex = f"{sp.latex(expr)} = 0"
            if r1 == r2:
                ans_latex = f"x = {r1} \\text{{（重根）}}"
            else:
                small, large = sorted([r1, r2])
                ans_latex = f"x = {small} \\text{{ 或 }} x = {large}"

        items.append((eq_latex, ans_latex))
    return items


def build_markdown(items, title="一元二次方程式練習"):
    q = "\n".join(f"{i}. 解一元二次方程式：${eq}$" for i, (eq, _) in enumerate(items, 1))
    a = "\n".join(f"{i}. ${ans}$" for i, (_, ans) in enumerate(items, 1))
    return f"# {title}\n\n{q}\n\n# 參考答案\n\n{a}\n"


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


st.set_page_config(page_title="解一元二次方程式出題機 & Markdown 轉 Word", layout="wide")
st.title("解一元二次方程式出題機 & Markdown 轉 Word 工具")

if shutil.which("pandoc") is None:
    st.error("伺服器找不到 Pandoc，請確認 packages.txt 已設定。")
    st.stop()

# 使用分頁切換「自動出題」與「自訂 Markdown 轉 Word」
tab1, tab2 = st.tabs(["📝 解一元二次方程式自動出題", "🔄 自訂 Markdown 轉 Word"])

# --- 分頁 1：解一元二次方程式出題機 ---
with tab1:
    col_opt1, col_opt2 = st.columns([2, 1])
    with col_opt1:
        n = st.slider("題數", 5, 50, 10)
    with col_opt2:
        allow_a_not_one = st.checkbox("包含二次項係數不為 1（a ≠ 1）", value=True)

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("一元二次方程式混合題型", type="primary"):
            st.session_state.md = build_markdown(
                generate_mixed_questions(n, allow_leading_coeff_not_one=allow_a_not_one),
                title="一元二次方程式混合題型練習",
            )
    with col_btn2:
        if st.button("產生基本整數／有理數根題目"):
            st.session_state.md = build_markdown(
                generate_basic_questions(n, allow_leading_coeff_not_one=allow_a_not_one),
                title="解一元二次方程式練習",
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
            file_name="quadratic_equations_exam.docx",
            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

# --- 分頁 2：自訂 Markdown 轉 Word 功能 ---
with tab2:
    st.caption("支援貼上純文字或上傳 `.md` 檔，內含的 LaTeX 數學公式（`$x^2$`）會自動轉為 Word 原生可編輯公式。")

    uploaded_file = st.file_uploader("選擇或拖曳 Markdown 檔案（選填）", type=["md", "txt"])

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

        if st.button("轉換並準備下載 Word", type="primary", disabled=not custom_md.strip()):
            try:
                docx_bytes = markdown_to_docx(custom_md)
                st.session_state.converted_docx = docx_bytes
                st.session_state.converted_name = f"{file_name.strip() or 'document'}.docx"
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