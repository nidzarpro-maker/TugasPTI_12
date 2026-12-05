"""
💰 Catatan Pengeluaran — Session-Based Expense Tracker
Data disimpan HANYA di st.session_state (memori sesi browser).
Saat tab/browser ditutup, semua data hilang. Tidak ada file/database.
"""

import base64
import html
import random
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st

# ─────────────────────────────────────────────
# KONFIGURASI
# ─────────────────────────────────────────────
st.set_page_config(page_title="Catatan Pengeluaran", page_icon="💰", layout="centered")

# Zona waktu WIB (UTC+7). Server Streamlit Cloud berjalan di UTC,
# jadi jam input dihitung manual agar tampil sesuai waktu Indonesia.
WIB = timezone(timedelta(hours=7))

# Kategori: nama -> emoji (urutan dict = urutan di selectbox)
KATEGORI = {
    "Makanan": "🍔",
    "Transport": "🚗",
    "Belanja": "🛍️",
    "Hiburan": "🎬",
    "Tagihan": "📱",
    "Kesehatan": "💊",
    "Tabungan": "🐷",
    "Lainnya": "📦",
}

# ─────────────────────────────────────────────
# CSS KUSTOM (tema pink pastel)
# ─────────────────────────────────────────────
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@400;600;700;800;900&display=swap');

:root {
    --primary: #ff8fab;
    --primary-dark: #fb6f92;
    --secondary: #a2d2ff;
    --accent: #ffd670;
    --text: #3d3d3d;
    --text-light: #8a8a8a;
    --card: #ffffff;
    --shadow: rgba(255, 143, 171, 0.15);
}

/* ===== Latar & font dasar ===== */
.stApp {
    background-color: #fef9f3;
    background-image:
        url("PASTEL_DECOR_URI"),
        radial-gradient(circle at 9% 16%, rgba(255, 143, 171, .15), transparent 18rem),
        radial-gradient(circle at 88% 34%, rgba(255, 214, 112, .13), transparent 17rem),
        radial-gradient(circle at 78% 88%, rgba(162, 210, 255, .17), transparent 20rem),
        radial-gradient(rgba(251, 111, 146, .11) 1px, transparent 1.5px),
        linear-gradient(160deg, #fef9f3 0%, #fff0f5 50%, #f0f8ff 100%);
    background-size: 100% 100%, auto, auto, auto, 28px 28px, auto;
    background-repeat: no-repeat, no-repeat, no-repeat, no-repeat, repeat, no-repeat;
    background-attachment: fixed;
    color: var(--text);
}
.stApp, .stApp p, .stApp label, .stApp input, .stApp button, .stApp li,
.stMarkdown, [data-testid="stWidgetLabel"] p {
    font-family: 'Nunito', sans-serif;
}
[data-testid="stWidgetLabel"] p { color: var(--text); font-weight: 700; }
.block-container { max-width: 640px; padding-top: 2.2rem; padding-bottom: 4rem; }

/* Sembunyikan elemen bawaan Streamlit */
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }

/* ===== Header ===== */
.app-title {
    font-family: 'Fredoka', 'Nunito', sans-serif;
    font-size: 2.2rem; font-weight: 600; margin: 0 0 .2rem 0;
    color: var(--primary-dark); letter-spacing: .2px;
    text-shadow: 0 2px 0 rgba(251, 111, 146, .12);
}
.app-subtitle { color: var(--text-light); font-size: .95rem; margin: 0 0 .8rem 0; }
.session-badge {
    display: inline-flex; align-items: center; gap: .5rem;
    background: #fff; border: 2px solid #d8f3dc; color: #2d6a4f;
    padding: .3rem .85rem; border-radius: 999px;
    font-size: .8rem; font-weight: 700;
    box-shadow: 0 4px 12px rgba(45, 106, 79, .08);
}
.pulse-dot {
    width: 10px; height: 10px; border-radius: 50%; background: #40c057;
    animation: pulse 1.6s ease-out infinite;
}
@keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(64, 192, 87, .55); }
    70%  { box-shadow: 0 0 0 10px rgba(64, 192, 87, 0); }
    100% { box-shadow: 0 0 0 0 rgba(64, 192, 87, 0); }
}

/* ===== Card total ===== */
.total-card {
    margin: 1.1rem 0 1rem 0; padding: 1.5rem 1.6rem; border-radius: 24px;
    background: linear-gradient(135deg, #ff8fab 0%, #fb6f92 100%);
    color: #fff; box-shadow: 0 12px 28px rgba(251, 111, 146, .35);
    position: relative; overflow: hidden;
}
.total-card::after {
    content: ""; position: absolute; right: -30px; top: -30px;
    width: 130px; height: 130px; border-radius: 50%;
    background: rgba(255, 214, 112, .35);
}
.total-label { font-size: .9rem; font-weight: 700; opacity: .92; }
.total-value { font-size: 2.3rem; font-weight: 900; line-height: 1.2; position: relative; z-index: 1; }

/* ===== Card statistik ===== */
.stat-card {
    background: var(--card); border-radius: 20px; padding: 1rem 1.2rem;
    box-shadow: 0 8px 22px var(--shadow); border: 2px solid #fff;
}
.stat-card.blue { border-color: #e3f1ff; }
.stat-card.yellow { border-color: #fff3cf; }
.stat-label { color: var(--text-light); font-size: .82rem; font-weight: 700; }
.stat-value { color: var(--text); font-size: 1.45rem; font-weight: 900; margin-top: .15rem; }

/* ===== Judul section ===== */
.section-title { font-size: 1.15rem; font-weight: 800; color: var(--text); margin: 1.6rem 0 .6rem 0; }
.section-title small { color: var(--text-light); font-weight: 600; font-size: .85rem; }

/* ===== Form ===== */
[data-testid="stForm"] {
    background: var(--card); border: 2px solid #ffe3ec; border-radius: 24px;
    padding: 1.4rem 1.4rem 1.1rem 1.4rem; box-shadow: 0 10px 26px var(--shadow);
}
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    border-radius: 16px !important; background: #fffafc !important;
    border: 2px solid #ffd6e0 !important; transition: border-color .2s, box-shadow .2s;
}
div[data-baseweb="base-input"] { background: transparent !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="select"] > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 4px rgba(255, 143, 171, .22) !important;
}
.stApp input { color: var(--text) !important; }

/* ===== Tombol utama (submit form) ===== */
[data-testid="stFormSubmitButton"] button {
    width: 100%; border: none; border-radius: 18px; padding: .75rem 1rem;
    background: linear-gradient(135deg, #ff8fab 0%, #fb6f92 100%);
    color: #fff; font-weight: 800; font-size: 1rem;
    box-shadow: 0 8px 20px rgba(251, 111, 146, .35);
    transition: transform .2s ease, box-shadow .2s ease;
}
[data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-3px) scale(1.02);
    box-shadow: 0 14px 28px rgba(251, 111, 146, .45); color: #fff;
}
[data-testid="stFormSubmitButton"] button:active { transform: translateY(0) scale(.99); }

/* ===== Tombol sekunder (hapus semua, ya, batal) ===== */
.stButton > button {
    border-radius: 16px; border: 2px solid #ffd6e0; background: #fff;
    color: var(--primary-dark); font-weight: 700; transition: all .2s ease;
}
.stButton > button:hover {
    background: #fff0f5; border-color: var(--primary); color: var(--primary-dark);
    transform: translateY(-2px);
}

/* ===== Item riwayat ===== */
.item-card {
    display: flex; align-items: center; gap: .9rem;
    background: var(--card); border-radius: 20px; padding: .85rem 1.1rem;
    box-shadow: 0 6px 18px var(--shadow); border: 2px solid #fff;
}
.item-card.slide-in { animation: slideIn .5s cubic-bezier(.2, .9, .3, 1.2); }
@keyframes slideIn {
    from { opacity: 0; transform: translateX(-36px); }
    to   { opacity: 1; transform: translateX(0); }
}
.item-emoji {
    flex: 0 0 auto; width: 46px; height: 46px; border-radius: 16px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.5rem; background: linear-gradient(135deg, #fff0f5, #f0f8ff);
}
.item-info { flex: 1 1 auto; min-width: 0; }
.item-name {
    font-weight: 800; color: var(--text);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.item-meta { color: var(--text-light); font-size: .8rem; font-weight: 600; }
.item-amount { flex: 0 0 auto; font-weight: 900; color: var(--primary-dark); font-size: 1rem; }

/* Baris item: tombol hapus tetap sejajar di layar kecil */
[class*="st-key-row_"] [data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .5rem; }
[class*="st-key-row_"] [data-testid="stColumn"] { min-width: 0 !important; }
[class*="st-key-row_"] { margin-bottom: .55rem; }

/* Tombol hapus (✕) berbentuk bulat */
[class*="st-key-del_"] button {
    min-width: 42px; height: 42px; min-height: 42px; padding: 0 .45rem;
    border-radius: 14px; border: 2px solid #ffd6e0; background: #fff;
    color: var(--primary-dark); font-weight: 800;
}
[class*="st-key-del_"] button:hover { background: var(--primary-dark); color: #fff; border-color: var(--primary-dark); }

/* ===== Empty state ===== */
.empty-state {
    text-align: center; padding: 2.2rem 1rem; border-radius: 24px;
    background: rgba(255, 255, 255, .7); border: 2px dashed #ffc2d4;
    color: var(--text-light); font-weight: 700;
}

/* ===== Alert ===== */
[data-testid="stAlert"] { border-radius: 16px; }

@media (prefers-reduced-motion: reduce) {
    .pulse-dot, .item-card.slide-in { animation: none; }
}
button:focus-visible, input:focus-visible, [role="combobox"]:focus-visible {
    outline: 3px solid #8a3150 !important; outline-offset: 3px !important;
}

@media (max-width: 600px) {
    .stApp {
        background-image:
            radial-gradient(circle at 9% 16%, rgba(255, 143, 171, .15), transparent 18rem),
            radial-gradient(circle at 88% 34%, rgba(255, 214, 112, .13), transparent 17rem),
            radial-gradient(rgba(251, 111, 146, .11) 1px, transparent 1.5px),
            linear-gradient(160deg, #fef9f3 0%, #fff0f5 50%, #f0f8ff 100%);
        background-size: auto, auto, 28px 28px, auto;
        background-repeat: no-repeat, no-repeat, repeat, no-repeat;
    }
    .block-container { padding: 1.2rem 1rem 3rem; }
    .app-title { font-size: 1.75rem; }
    .total-card { padding: 1.2rem; border-radius: 20px; }
    .total-value { font-size: clamp(1.55rem, 8vw, 2.1rem); overflow-wrap: anywhere; }
    .item-card { gap: .6rem; padding: .7rem; border-radius: 16px; }
    .item-emoji { width: 40px; height: 40px; }
    .item-amount { font-size: .88rem; }
}</style>
"""

decor_path = Path(__file__).parent / "assets" / "pastel_decor.svg"
decor_data = base64.b64encode(decor_path.read_bytes()).decode("ascii")
CUSTOM_CSS = CUSTOM_CSS.replace(
    "PASTEL_DECOR_URI", f"data:image/svg+xml;base64,{decor_data}"
)

# ─────────────────────────────────────────────
# FUNGSI BANTU
# ─────────────────────────────────────────────
def format_rupiah(angka: int) -> str:
    """Ubah 25000 menjadi 'Rp 25.000'."""
    return "Rp " + f"{int(angka):,}".replace(",", ".")


def buat_id() -> str:
    """ID unik: timestamp (ms) + angka acak."""
    return f"{int(time.time() * 1000)}_{random.randint(1000, 9999)}"


def jam_dari_iso(iso_string: str) -> str:
    """Ambil jam HH:MM dari string waktu ISO."""
    return datetime.fromisoformat(iso_string).strftime("%H:%M")


def tanggal_dari_iso(iso_string: str) -> str:
    """Tampilkan tanggal dalam format Indonesia."""
    return datetime.fromisoformat(iso_string).strftime("%d/%m/%Y")


# ─────────────────────────────────────────────
# INISIALISASI SESSION STATE
# ─────────────────────────────────────────────
# Dijalankan setiap rerun, tapi hanya membuat nilai awal jika key belum ada.
if "expenses" not in st.session_state:
    st.session_state.expenses = []        # daftar pengeluaran (terbaru di index 0)
if "form_error" not in st.session_state:
    st.session_state.form_error = None    # pesan error validasi form
if "confirm_clear" not in st.session_state:
    st.session_state.confirm_clear = False  # status dialog konfirmasi hapus semua
if "new_id" not in st.session_state:
    st.session_state.new_id = None        # id item yang baru ditambah (untuk animasi)
if "theme" not in st.session_state:
    st.session_state.theme = "Cerah"


# ─────────────────────────────────────────────
# CALLBACK (dijalankan SEBELUM halaman digambar ulang,
# sehingga total & daftar langsung ter-update)
# ─────────────────────────────────────────────
def tambah_pengeluaran():
    nama = (st.session_state.get("in_name") or "").strip()
    jumlah = st.session_state.get("in_amount")
    kategori = st.session_state.get("in_cat")
    tanggal = st.session_state.get("in_date")

    # Validasi
    if not nama:
        st.session_state.form_error = "Nama pengeluaran wajib diisi."
        return
    if jumlah is None or int(jumlah) < 1:
        st.session_state.form_error = "Jumlah harus berupa angka minimal Rp 1."
        return
    if kategori is None:
        st.session_state.form_error = "Silakan pilih kategori terlebih dahulu."
        return
    if tanggal is None:
        st.session_state.form_error = "Silakan pilih tanggal pengeluaran terlebih dahulu."
        return

    expense = {
        "id": buat_id(),
        "name": nama,
        "amount": int(jumlah),
        "category": kategori,
        "date": tanggal.isoformat(),
        "time": datetime.now(WIB).isoformat(timespec="seconds"),
    }
    st.session_state.expenses.insert(0, expense)  # "unshift": item terbaru di atas
    st.session_state.new_id = expense["id"]
    st.session_state.form_error = None

    # Kosongkan form setelah sukses
    st.session_state.in_name = ""
    st.session_state.in_amount = None
    st.session_state.in_cat = None
    st.session_state.in_date = None
    st.toast(f"{KATEGORI.get(kategori, '📦')} {nama} ditambahkan!", icon="✅")


def hapus_item(expense_id: str):
    st.session_state.expenses = [e for e in st.session_state.expenses if e["id"] != expense_id]


def minta_konfirmasi():
    st.session_state.confirm_clear = True


def batal_hapus_semua():
    st.session_state.confirm_clear = False


def hapus_semua():
    st.session_state.expenses = []
    st.session_state.confirm_clear = False


# ─────────────────────────────────────────────
# TAMPILAN
# ─────────────────────────────────────────────
st.radio("Tema tampilan", ["Cerah", "Malam"], horizontal=True, key="theme")

NIGHT_THEME_CSS = """
<style>
:root {
    --primary: #f3a9c4;
    --primary-dark: #ffc0d5;
    --secondary: #b8c8ff;
    --accent: #f4d28c;
    --text: #f5eff8;
    --text-light: #c4b9d0;
    --card: #28263b;
    --shadow: rgba(5, 4, 18, .38);
}
.stApp {
    background-color: #171626;
    background-image:
        url("PASTEL_DECOR_URI"),
        radial-gradient(circle at 12% 12%, rgba(99, 86, 150, .28), transparent 22rem),
        radial-gradient(circle at 88% 36%, rgba(103, 74, 125, .24), transparent 20rem),
        radial-gradient(rgba(219, 204, 255, .12) 1px, transparent 1.5px),
        linear-gradient(160deg, #171626 0%, #211c32 52%, #182537 100%);
    background-size: 100% 100%, auto, auto, 30px 30px, auto;
    background-repeat: no-repeat, no-repeat, no-repeat, repeat, no-repeat;
    color: var(--text);
}
.app-subtitle, .item-meta, .stat-label, .section-title small,
[data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] p { color: var(--text-light) !important; }
.session-badge { background: #28263b; border-color: #426451; color: #a7e5bd; }
.stApp [data-testid="stExpander"] { background: var(--card); border-color: #49394f; }
.stApp [data-baseweb="popover"], .stApp [data-baseweb="menu"], .stApp [role="listbox"] {
    background: #28263b !important; color: var(--text) !important;
}
.stApp [role="option"] { color: var(--text) !important; }
.stApp [role="option"]:hover { background: #40334f !important; }
.total-card { background: linear-gradient(135deg, #6856a6 0%, #995f91 100%); }
.total-card::after { background: rgba(255, 214, 112, .22); }
.stat-card { background: var(--card); border-color: #3c3851; }
.stat-card.blue { border-color: #39445f; }
.stat-card.yellow { border-color: #514737; }
[data-testid="stForm"] { background: var(--card); border-color: #49394f; }
div[data-baseweb="input"], div[data-baseweb="select"] > div {
    background: #fffafc !important; border-color: #d9c8d8 !important;
}
.stApp input, .stApp textarea, [data-baseweb="select"] * { color: #171717 !important; }
.stApp input::placeholder, .stApp textarea::placeholder { color: #716a72 !important; }
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(135deg, #9a6cbd 0%, #c177a0 100%);
    box-shadow: 0 8px 20px rgba(5, 4, 18, .3);
}
.stButton > button { background: #302a40; border-color: #63506a; color: #ffd0df; }
.stButton > button:hover { background: #40334f; border-color: #b080a0; color: #fff0f6; }
.item-card { background: #fff7fb; border-color: #ead9e5; }
.item-name { color: #171717 !important; }
.item-meta { color: #625762 !important; }
.item-emoji { background: linear-gradient(135deg, #3b304b, #2c3549); }
.item-amount { color: #8a3150; }
[class*="st-key-del_"] button { background: #302a40; border-color: #63506a; color: #ffd0df; }
.empty-state { background: rgba(40, 38, 59, .86); border-color: #68506f; color: var(--text-light); }
[data-testid="stAlert"] { background: #28263b; color: var(--text); border: 1px solid #49415c; }
button:focus-visible, input:focus-visible, [role="combobox"]:focus-visible {
    outline-color: #ffe08a !important;
}
@media (max-width: 600px) {
    .stApp {
        background-image:
            radial-gradient(circle at 12% 12%, rgba(99, 86, 150, .28), transparent 22rem),
            radial-gradient(circle at 88% 36%, rgba(103, 74, 125, .24), transparent 20rem),
            radial-gradient(rgba(219, 204, 255, .12) 1px, transparent 1.5px),
            linear-gradient(160deg, #171626 0%, #211c32 52%, #182537 100%);
        background-size: auto, auto, 30px 30px, auto;
        background-repeat: no-repeat, no-repeat, repeat, no-repeat;
    }
}
</style>
"""
night_theme = st.session_state.theme == "Malam"
theme_css = NIGHT_THEME_CSS.replace(
    "PASTEL_DECOR_URI", f"data:image/svg+xml;base64,{decor_data}"
) if night_theme else ""
st.markdown(CUSTOM_CSS + theme_css, unsafe_allow_html=True)

expenses = st.session_state.expenses
jumlah_item = len(expenses)
total = sum(e["amount"] for e in expenses)
totals_by_category = {
    category: sum(e["amount"] for e in expenses if e["category"] == category)
    for category in KATEGORI
}

# --- 1. Header ---
st.markdown(
    '<h1 class="app-title">💰 Catatan Pengeluaran</h1>'
    '<p class="app-subtitle">Ini adalah pencatatan keuangan sementara! Jika <strong>web ditutup</strong> maka data akan terhapus juga.</p>'
    '<span class="session-badge"><span class="pulse-dot"></span>Session aktif</span>',
    unsafe_allow_html=True,
)

with st.expander("🎵 Musik latar", expanded=False):
    st.caption("Instrumental lembut dan ceria. Tekan putar untuk mulai; musik akan berulang.")
    st.audio("assets/bgm_tenang_ceria.wav", format="audio/wav", loop=True, autoplay=False)
st.markdown(
    f'<div class="total-card"><div class="total-label">Total pengeluaran</div>'
    f'<div class="total-value">{format_rupiah(total)}</div></div>',
    unsafe_allow_html=True,
)

# --- 2. Statistik dan ringkasan kategori ---
col_a, col_b = st.columns([1, 2])
with col_a:
    st.markdown(
        f'<div class="stat-card blue"><div class="stat-label">🧾 Jumlah item</div>'
        f'<div class="stat-value">{jumlah_item}</div></div>',
        unsafe_allow_html=True,
    )
with col_b:
    st.markdown('<div class="section-title">Ringkasan kategori</div>', unsafe_allow_html=True)
    if expenses:
        for category, category_total in sorted(totals_by_category.items(), key=lambda item: item[1], reverse=True):
            if category_total:
                share = category_total / total
                st.progress(share, text=f"{KATEGORI[category]} {category}: {format_rupiah(category_total)} ({share:.0%})")
    else:
        st.caption("Ringkasan muncul setelah ada pengeluaran.")

# --- 3. Form input ---
st.markdown('<div class="section-title">✏️ Tambah pengeluaran</div>', unsafe_allow_html=True)

with st.form("form_pengeluaran", border=False):
    st.text_input(
        "Nama pengeluaran",
        max_chars=40,
        placeholder="Contoh: Nasi goreng, Ojek online…",
        key="in_name",
    )
    st.date_input(
        "Tanggal pengeluaran",
        value=None,
        key="in_date",
    )
    st.number_input(
        "Jumlah (Rupiah)",
        min_value=1,
        value=None,
        step=1000,
        format="%d",
        placeholder="Contoh: 25000",
        key="in_amount",
    )
    st.selectbox(
        "Kategori",
        options=list(KATEGORI.keys()),
        index=None,
        placeholder="Pilih kategori...",
        format_func=lambda k: f"{KATEGORI[k]} {k}",
        key="in_cat",
    )
    st.form_submit_button("+ Tambah Pengeluaran", on_click=tambah_pengeluaran)

if st.session_state.form_error:
    st.error(st.session_state.form_error, icon="⚠️")

# --- 5. Riwayat dengan pencarian dan filter ---
st.markdown(
    f'<div class="section-title">Riwayat <small>({jumlah_item} item)</small></div>',
    unsafe_allow_html=True,
)
filter_col, search_col = st.columns([1, 2])
with filter_col:
    kategori_filter = st.selectbox("Filter kategori", ["Semua kategori", *KATEGORI.keys()], key="filter_kategori")
with search_col:
    pencarian = st.text_input("Cari pengeluaran", placeholder="Ketik nama pengeluaran...", key="cari_pengeluaran")

filtered_expenses = [
    e for e in expenses
    if (kategori_filter == "Semua kategori" or e["category"] == kategori_filter)
    and pencarian.strip().casefold() in e["name"].casefold()
]

if not filtered_expenses:
    empty_message = (
        "Belum ada pengeluaran. Yuk mulai catat!" if not expenses
        else "Tidak ada pengeluaran yang cocok dengan pencarian."
    )
    st.markdown(
        f'<div class="empty-state">{empty_message}</div>',
        unsafe_allow_html=True,
    )
else:
    id_baru = st.session_state.pop("new_id", None)
    for e in filtered_expenses:
        emoji = KATEGORI.get(e["category"], "📦")
        kelas = "item-card slide-in" if e["id"] == id_baru else "item-card"
        kartu = (
            f'<div class="{kelas}">'
            f'<div class="item-emoji">{emoji}</div>'
            f'<div class="item-info">'
            f'<div class="item-name">{html.escape(e["name"])}</div>'
            f'<div class="item-meta">{html.escape(e["category"])} • {tanggal_dari_iso(e.get("date", e["time"]))} pukul {jam_dari_iso(e["time"])}</div>'
            f"</div>"
            f'<div class="item-amount">{format_rupiah(e["amount"])}</div>'
            f"</div>"
        )
        with st.container(key=f"row_{e['id']}"):
            c1, c2 = st.columns([6, 1], vertical_alignment="center")
            c1.markdown(kartu, unsafe_allow_html=True)
            c2.button("Hapus", key=f"del_{e['id']}", on_click=hapus_item, args=(e["id"],), help=f"Hapus {e['name']}")

# --- 6. Hapus semua dengan konfirmasi ---
if expenses:
    st.write("")
    if not st.session_state.confirm_clear:
        st.button("🗑️ Hapus Semua", on_click=minta_konfirmasi)
    else:
        st.warning(f"Yakin ingin menghapus semua {jumlah_item} pengeluaran? Tindakan ini tidak bisa dibatalkan.", icon="🗑️")
        k1, k2 = st.columns(2)
        k1.button("Ya, hapus semua", on_click=hapus_semua, key="btn_ya")
        k2.button("Batal", on_click=batal_hapus_semua, key="btn_batal")
