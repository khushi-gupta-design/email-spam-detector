import re
import joblib
import nltk
import streamlit as st
from nltk.corpus import stopwords

nltk.download("stopwords", quiet=True)

st.set_page_config(page_title="Spam Shield", page_icon="🛡️", layout="centered")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #1e1b4b 0%, #4c1d95 55%, #be185d 100%); }
.hero { text-align:center; padding: 10px 0 20px 0; }
.hero h1 { color:#fff; font-size:46px; margin-bottom:0; }
.hero p { color:#e9d5ff; font-size:17px; }
[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.95); color:#111; border-radius:14px; font-size:16px;
}
[data-testid="stTextArea"] label p { color:#fff !important; font-size:16px; }
.stButton > button {
    background: linear-gradient(90deg, #f59e0b, #ec4899); color:#fff; border:none;
    border-radius:12px; padding:10px 24px; font-weight:700; font-size:16px;
}
.stButton > button:hover { transform: scale(1.04); color:#fff; }
.card { border-radius:18px; padding:22px; text-align:center; color:#fff; margin-top:18px; }
.spam { background: linear-gradient(135deg, #ef4444, #b91c1c); }
.safe { background: linear-gradient(135deg, #22c55e, #15803d); }
.card h2 { margin:0; font-size:34px; color:#fff; }
.card p { margin:6px 0 0 0; font-size:17px; color:#fff; }
.foot { text-align:center; color:#ddd6fe; font-size:13px; margin-top:30px; }
</style>
""", unsafe_allow_html=True)

model = joblib.load("models/spam_model.pkl")
tfidf = joblib.load("models/tfidf.pkl")

html_junk = {"nbsp", "font", "arial", "face", "size", "color", "helvetica",
             "verdana", "sans", "serif", "width", "height", "border",
             "align", "center", "style", "class", "href", "span", "div",
             "spamassassin", "com", "net"}
stop_words = set(stopwords.words("english")) | html_junk

def clean_text(text):
    text = text.lower()
    text = re.sub(r"<(style|script).*?</\1>", " ", text, flags=re.S)
    text = re.sub(r"<.*?>", " ", text)
    text = re.sub(r"&[a-z]+;|&#\d+;", " ", text)
    text = re.sub(r"http\S+|www\S+", " ", text)
    text = re.sub(r"[^a-z\s]", " ", text)
    words = [w for w in text.split() if w not in stop_words and len(w) > 2]
    return " ".join(words)

SPAM_EX = "Congratulations! You have won a FREE prize. Click here now to claim your money. Limited offer, please send your email address and business information."
HAM_EX = "Hi team, the meeting is scheduled for tomorrow at 10 am. Please send me the project report before that. Thanks."

if "email" not in st.session_state:
    st.session_state["email"] = ""

def load_example(text):
    st.session_state["email"] = text

st.markdown("""
<div class="hero">
  <h1>🛡️ Spam Shield</h1>
  <p>Paste an email and let AI tell you if it is spam or safe</p>
</div>
""", unsafe_allow_html=True)

c1, c2 = st.columns(2)
c1.button("🎁 Try a spam example", on_click=load_example, args=(SPAM_EX,))
c2.button("📧 Try a normal email", on_click=load_example, args=(HAM_EX,))

st.text_area("✉️ Paste your email here:", height=200, key="email")

if st.button("🔍 Check Email"):
    text = st.session_state["email"]
    if text.strip() == "":
        st.warning("Please paste an email first.")
    else:
        vec = tfidf.transform([clean_text(text)])
        prob = float(model.predict_proba(vec)[0][1])
        if prob >= 0.5:
            st.markdown(f"""<div class="card spam"><h2>🚨 SPAM DETECTED</h2>
            <p>Spam probability: {prob:.0%}</p></div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""<div class="card safe"><h2>✅ LOOKS SAFE</h2>
            <p>Spam probability: {prob:.0%}</p></div>""", unsafe_allow_html=True)
        st.progress(prob)

st.markdown('<div class="foot">Logistic Regression + TF-IDF | Test accuracy 97.35%</div>',
            unsafe_allow_html=True)