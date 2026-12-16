import streamlit as st
import pandas as pd
import sqlite3
from datetime import date, timedelta
from pathlib import Path
import random

DB = Path(__file__).with_name("wasteless.db")

st.set_page_config(page_title="WasteLess AI", page_icon="🌿", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { --green:#064b3b; --green2:#08794f; --mint:#e7f6ec; }
.stApp { background:#f3f6f8; color:#172b3a; }
[data-testid="stSidebar"] {background:linear-gradient(180deg,#043d32,#07513d); }
[data-testid="stSidebar"] * {color:#f3fff8 !important;}
.block-container {padding-top:1.1rem; padding-bottom:2rem; max-width:1500px;}
.hero {background:linear-gradient(100deg,rgba(0,44,34,.96),rgba(0,65,46,.72)), url('https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1600&q=80'); background-size:cover;background-position:center;border-radius:18px;padding:26px 30px;color:white;margin-bottom:18px;box-shadow:0 8px 25px #1233;}
.hero h1 {font-size:36px;margin:0;font-weight:800;color:white}
.hero p {font-size:17px;margin:5px 0 0;color:#e4fff0}
.kpi {background:white;border:1px solid #e2e9ed;border-radius:15px;padding:17px 18px;min-height:128px;box-shadow:0 3px 12px #19321a0a}
.kpi .label {font-size:14px;color:#5d6b78;font-weight:600}
.kpi .value {font-size:29px;font-weight:800;color:#122638;margin:5px 0}
.kpi .hint {font-size:13px;color:#13834e;font-weight:700}
.section {font-size:21px;font-weight:800;color:#122638;margin:5px 0 12px}
div[data-testid="stMetric"] {background:white;padding:16px;border:1px solid #e2e9ed;border-radius:14px}
.stButton>button {background:#08794f;color:white;border:0;border-radius:10px;font-weight:700}
.stButton>button:hover {background:#05623f;color:white;border:0}
.stTabs [data-baseweb="tab-list"] {gap:8px}
.stTabs [data-baseweb="tab"] {background:#e7edf0;border-radius:9px 9px 0 0;padding:10px 18px;color:#193344;font-weight:700}
.stTabs [aria-selected="true"] {background:#08794f !important;color:white !important}
.small-note {color:#647482;font-size:12px}
</style>
""", unsafe_allow_html=True)

def conn():
    c=sqlite3.connect(DB, check_same_thread=False)
    c.execute("""CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY, day TEXT, product TEXT, quantity REAL, revenue REAL)""")
    c.execute("""CREATE TABLE IF NOT EXISTS waste(id INTEGER PRIMARY KEY, day TEXT, product TEXT, quantity REAL, reason TEXT)""")
    c.commit()
    return c

db=conn()
def read(table):
    return pd.read_sql_query(f"SELECT * FROM {table} ORDER BY day DESC", db)

sales=read("sales")
waste=read("waste")

# Seed demo records only on first launch
if sales.empty:
    today=date.today()
    demo=[]
    products=["Toyuq yeməyi","Tərəvəz salatı","Plov","Şorba","Desert"]
    for i in range(21):
        d=today-timedelta(days=20-i)
        for p in products:
            q=max(3, random.randint(12,35)+int(5*((i%7)/6)))
            price={"Toyuq yeməyi":8.5,"Tərəvəz salatı":5.0,"Plov":7.0,"Şorba":4.0,"Desert":4.5}[p]
            demo.append((d.isoformat(),p,q,round(q*price,2)))
    db.executemany("INSERT INTO sales(day,product,quantity,revenue) VALUES(?,?,?,?)",demo)
    db.executemany("INSERT INTO waste(day,product,quantity,reason) VALUES(?,?,?,?)",[
        ((today-timedelta(days=2)).isoformat(),"Tərəvəz salatı",2.4,"Artıq hazırlanma"),
        ((today-timedelta(days=1)).isoformat(),"Toyuq yeməyi",1.2,"Az sifariş"),
        (today.isoformat(),"Desert",0.8,"Müştəri tələbinin azalması")])
    db.commit()
    sales=read("sales"); waste=read("waste")

sales["day"]=pd.to_datetime(sales["day"])
waste["day"]=pd.to_datetime(waste["day"])
today=pd.Timestamp(date.today())
today_sales=sales[sales.day.dt.date==date.today()]
today_revenue=float(today_sales.revenue.sum())
today_waste=float(waste[waste.day.dt.date==date.today()].quantity.sum())
daily=sales.groupby(sales.day.dt.date).revenue.sum().reset_index(name="revenue")
daily.columns=["day","revenue"]
daily=daily.sort_values("day")
recent_avg=float(daily.tail(7).revenue.mean()) if not daily.empty else 0
forecast=round(recent_avg*1.04,2)
total_waste=float(waste.quantity.sum())
savings=round(total_waste*6.5,2)

with st.sidebar:
    st.markdown("## 🌿 WasteLess AI")
    st.caption("Restoran İdarəetmə Sistemi")
    page=st.radio("MENYU",["Ana Səhifə","AI Proqnozu","Satış Məlumatları","Tullantıların Qeydiyyatı","Hesabatlar","Haqqında"],label_visibility="collapsed")
    st.markdown("---")
    st.success("● Sistem aktivdir")
    st.markdown("**Daha az israf, daha yaşıl gələcək!**")
    st.caption("WasteLess AI • Demo prototip")

if page=="Ana Səhifə":
    st.markdown(f"""<div class="hero"><h1>🌿 WasteLess AI</h1><p>Ağıllı proqnozla qida israfına son!</p></div>""",unsafe_allow_html=True)
    cols=st.columns(4)
    cards=[
        ("Bugünkü satış",f"{today_revenue:,.0f} AZN","↗ Satış məlumatlarına əsasən"),
        ("AI proqnozu (sabah)",f"{forecast:,.0f} AZN","↗ Son 7 günün orta göstəricisi"),
        ("Bugünkü tullantı",f"{today_waste:.1f} kq","↓ Tullantı qeydləri"),
        ("Potensial qənaət",f"{savings:,.0f} AZN","♻ Təxmini ümumi qənaət"),
    ]
    for c,(label,value,hint) in zip(cols,cards):
        c.markdown(f'<div class="kpi"><div class="label">{label}</div><div class="value">{value}</div><div class="hint">{hint}</div></div>',unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.25,1])
    with left:
        st.markdown('<div class="section">📈 Satış dinamikası</div>',unsafe_allow_html=True)
        if not daily.empty:
            chart=daily.tail(14).set_index("day")
            st.line_chart(chart, height=280, color="#08794f")
        else: st.info("Satış məlumatı yoxdur.")
    with right:
        st.markdown('<div class="section">🗑 Son tullantılar</div>',unsafe_allow_html=True)
        if not waste.empty:
            recent=waste.head(5).copy()
            recent["day"]=recent.day.dt.strftime("%d.%m.%Y")
            recent.columns=["ID","Tarix","Məhsul","Miqdar (kq)","Səbəb"]
            st.dataframe(recent[["Tarix","Məhsul","Miqdar (kq)","Səbəb"]],hide_index=True,use_container_width=True)
        else: st.info("Hələ tullantı qeydi yoxdur.")
    st.markdown('<div class="section">🌱 Həftəlik göstəricilər</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3)
    a.metric("Ümumi satış",f"{sales[sales.day>=today-pd.Timedelta(days=7)].revenue.sum():,.0f} AZN")
    b.metric("Qida tullantısı",f"{waste[waste.day>=today-pd.Timedelta(days=7)].quantity.sum():.1f} kq")
    c.metric("Qeyd sayı",f"{len(waste)}")

elif page=="AI Proqnozu":
    st.title("🤖 AI Satış Proqnozu")
    st.write("Sistem son 7 günün satış ortalamasını hesablayır və sabah üçün ilkin proqnoz verir.")
    st.metric("Sabah üçün təxmini satış",f"{forecast:,.2f} AZN",f"{(forecast-recent_avg):+,.2f} AZN son 7 günün ortalamasına nisbətən")
    st.info("Bu versiyada şəffaf baza proqnozu istifadə olunur. Real restoran məlumatları toplandıqdan sonra model Random Forest və ya digər ML alqoritmi ilə öyrədilə bilər.")
    st.markdown("### Son 14 günün satışları")
    st.bar_chart(daily.tail(14).set_index("day"),color="#168653")
    st.markdown("### Məhsul üzrə satış həcmi")
    by_product=sales.groupby("product").quantity.sum().sort_values(ascending=False)
    st.bar_chart(by_product,color="#2777c8")
    st.caption("Proqnoz demo məlumatlarına əsaslana bilər; real nəticə kimi qəbul edilməməlidir.")

elif page=="Satış Məlumatları":
    st.title("🛒 Satış məlumatları")
    with st.form("sale_form",clear_on_submit=True):
        c1,c2=st.columns(2)
        day=c1.date_input("Tarix",date.today())
        product=c2.selectbox("Məhsul",["Toyuq yeməyi","Tərəvəz salatı","Plov","Şorba","Desert","Digər"])
        c3,c4=st.columns(2)
        qty=c3.number_input("Satılan say (ədəd)",min_value=0.0,value=1.0,step=1.0)
        price=c4.number_input("Ümumi satış (AZN)",min_value=0.0,value=8.5,step=0.5)
        submitted=st.form_submit_button("＋ Satışı yadda saxla",use_container_width=True)
        if submitted:
            db.execute("INSERT INTO sales(day,product,quantity,revenue) VALUES(?,?,?,?)",(day.isoformat(),product,qty,price))
            db.commit()
            st.success("Satış məlumatı yadda saxlanıldı.")
            st.rerun()
    st.markdown("### Satış tarixçəsi")
    s=read("sales"); s["day"]=pd.to_datetime(s.day).dt.strftime("%d.%m.%Y")
    st.dataframe(s.rename(columns={"day":"Tarix","product":"Məhsul","quantity":"Say","revenue":"Satış (AZN)"}),hide_index=True,use_container_width=True)

elif page=="Tullantıların Qeydiyyatı":
    st.title("♻ Tullantıların qeydiyyatı")
    with st.form("waste_form",clear_on_submit=True):
        c1,c2=st.columns(2)
        day=c1.date_input("Tarix",date.today(),key="wday")
        product=c2.selectbox("Məhsul",["Toyuq yeməyi","Tərəvəz salatı","Plov","Şorba","Desert","Digər"],key="wprod")
        qty=st.number_input("Tullantı miqdarı (kq)",min_value=0.0,value=0.5,step=0.1)
        reason=st.selectbox("Səbəb",["Artıq hazırlanma","Az sifariş","Məhsulun xarab olması","Müştəri tələbinin azalması","Digər"])
        submitted=st.form_submit_button("＋ Tullantını qeyd et",use_container_width=True)
        if submitted:
            db.execute("INSERT INTO waste(day,product,quantity,reason) VALUES(?,?,?,?)",(day.isoformat(),product,qty,reason))
            db.commit()
            st.success("Tullantı qeydi yadda saxlanıldı.")
            st.rerun()
    st.markdown("### Tullantı tarixçəsi")
    w=read("waste"); w["day"]=pd.to_datetime(w.day).dt.strftime("%d.%m.%Y")
    st.dataframe(w.rename(columns={"day":"Tarix","product":"Məhsul","quantity":"Miqdar (kq)","reason":"Səbəb"}),hide_index=True,use_container_width=True)

elif page=="Hesabatlar":
    st.title("📊 Hesabatlar")
    c1,c2=st.columns(2)
    with c1:
        st.markdown("### Məhsullar üzrə satış gəliri")
        st.bar_chart(sales.groupby("product").revenue.sum(),color="#08794f")
    with c2:
        st.markdown("### Səbəblərə görə tullantı")
        if not waste.empty:
            st.bar_chart(waste.groupby("reason").quantity.sum(),color="#e58b32")
    st.markdown("### Məlumatları CSV kimi yüklə")
    csv=sales.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇ Satış hesabatını yüklə",csv,"satish_hesabati.csv","text/csv")
    wc=waste.to_csv(index=False).encode("utf-8-sig")
    st.download_button("⬇ Tullantı hesabatını yüklə",wc,"tullanti_hesabati.csv","text/csv")

else:
    st.title("🌍 WasteLess AI haqqında")
    st.markdown("""
    **WasteLess AI** restoranlarda satış məlumatlarını izləmək, növbəti gün üçün satış tələbatını təxmin etmək və qida tullantılarını azaltmağa kömək etmək məqsədilə hazırlanmış tədris prototipidir.

    **Əsas imkanlar**
    - Satış məlumatlarının qeydiyyatı və tarixçəsi
    - Sadə statistik satış proqnozu
    - Qida tullantılarının səbəb və miqdar üzrə izlənməsi
    - Qrafiklər və CSV hesabatları
    - Məlumatların lokal SQLite bazasında saxlanması

    **Texnologiyalar:** Python, Streamlit, Pandas, SQLite.

    **Vacib qeyd:** İlk açılışda nümayiş üçün nümunə məlumatlar yaradılır. Bunlar real restoran məlumatları deyil. Layihənin real dəqiqliyini qiymətləndirmək üçün restoranın faktiki satış məlumatları ilə sınaq aparılmalıdır.
    """)
