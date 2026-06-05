import streamlit as st
from textblob import TextBlob
import plotly.graph_objects as go

# ── Page config ──────────────────────────────────────────────
st.set_page_config(
    page_title="Sentiment Analyzer",
    page_icon="🧠",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .stTextArea textarea { font-size: 15px; border-radius: 10px; }
    .result-box {
        padding: 1.2rem 1.5rem;
        border-radius: 12px;
        margin-top: 1rem;
        font-size: 15px;
    }
    .positive  { background: #d4edda; border-left: 5px solid #28a745; color: #155724; }
    .negative  { background: #f8d7da; border-left: 5px solid #dc3545; color: #721c24; }
    .neutral   { background: #e2e3e5; border-left: 5px solid #6c757d; color: #383d41; }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────
st.title("🧠 Sentiment Analyzer")
st.markdown("TextBlob-powered sentiment detection — Positive, Negative, ya Neutral")
st.divider()

# ── Example buttons ───────────────────────────────────────────
st.markdown("**Quick examples:**")
col1, col2, col3 = st.columns(3)

examples = {
    "😊 Positive": "This product is absolutely amazing! I love it so much.",
    "😞 Negative": "Terrible experience. Worst service I have ever seen.",
    "😐 Neutral":  "The package arrived on Tuesday as expected.",
}

selected_example = None
for col, (label, text) in zip([col1, col2, col3], examples.items()):
    if col.button(label, use_container_width=True):
        selected_example = text

# ── Text input ────────────────────────────────────────────────
default_text = selected_example if selected_example else ""
user_text = st.text_area(
    "Apna text yahan likho:",
    value=default_text,
    height=140,
    placeholder="Koi bhi review, tweet, ya sentence type karo...",
)

analyze_btn = st.button("🔍 Analyze Sentiment", type="primary", use_container_width=True)

# ── Analysis ──────────────────────────────────────────────────
if analyze_btn:
    if not user_text.strip():
        st.warning("⚠️ Pehle kuch text likho!")
    else:
        blob     = TextBlob(user_text)
        polarity = blob.sentiment.polarity        # -1 to +1
        subjectivity = blob.sentiment.subjectivity  # 0 to 1

        # Map to label
        if polarity > 0.1:
            label, css, emoji = "Positive", "positive", "😊"
        elif polarity < -0.1:
            label, css, emoji = "Negative", "negative", "😞"
        else:
            label, css, emoji = "Neutral",  "neutral",  "😐"

        # ── Result badge ──
        st.markdown(f"""
        <div class="result-box {css}">
            <strong>{emoji} Sentiment: {label}</strong><br>
            Polarity Score: <strong>{polarity:.2f}</strong> &nbsp;|&nbsp;
            Subjectivity: <strong>{subjectivity:.2f}</strong>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # ── Gauge chart ──
        fig = go.Figure(go.Indicator(
            mode  = "gauge+number",
            value = round(polarity, 2),
            title = {"text": "Polarity Score (-1 → Negative, +1 → Positive)"},
            gauge = {
                "axis"  : {"range": [-1, 1], "tickwidth": 1},
                "bar"   : {"color": "#28a745" if polarity > 0.1 else "#dc3545" if polarity < -0.1 else "#6c757d"},
                "steps" : [
                    {"range": [-1, -0.1], "color": "#f8d7da"},
                    {"range": [-0.1, 0.1], "color": "#e2e3e5"},
                    {"range": [0.1,  1],  "color": "#d4edda"},
                ],
                "threshold": {
                    "line" : {"color": "black", "width": 3},
                    "thickness": 0.8,
                    "value": polarity,
                },
            },
        ))
        fig.update_layout(height=280, margin=dict(t=40, b=10, l=20, r=20))
        st.plotly_chart(fig, use_container_width=True)

        # ── Metrics row ──
        c1, c2, c3 = st.columns(3)
        c1.metric("Sentiment",    label)
        c2.metric("Polarity",     f"{polarity:.2f}",     help="-1 (very negative) to +1 (very positive)")
        c3.metric("Subjectivity", f"{subjectivity:.2f}", help="0 (objective) to 1 (subjective)")

        # ── Word-level breakdown ──
        with st.expander("📝 Word-level breakdown dekho"):
            words = user_text.split()
            rows  = []
            for w in words:
                p = TextBlob(w).sentiment.polarity
                if p > 0.1:
                    icon = "🟢"
                elif p < -0.1:
                    icon = "🔴"
                else:
                    icon = "⚪"
                rows.append(f"{icon} **{w}** ({p:.2f})")
            st.markdown("  \n".join(rows))

# ── Footer ────────────────────────────────────────────────────
st.divider()
st.caption("Built with Streamlit + TextBlob · Run: `streamlit run sentiment_app.py`")
