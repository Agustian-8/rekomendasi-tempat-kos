import pickle
import numpy as np
import streamlit as st
from streamlit_option_menu import option_menu
import pandas as pd
import plotly.express as px
from surprise import Reader, Dataset, SVD
from surprise.model_selection import train_test_split
from surprise import accuracy

# Atur tema Streamlit
st.set_page_config(
    page_title="A-KOST",
    page_icon=":house:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# # Fungsi untuk memuat file CSS kustom
# def load_css(file_name):
#     try:
#         with open(file_name) as f:
#             st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
#     except FileNotFoundError:
#         st.error(f"File CSS '{file_name}' tidak ditemukan. Pastikan file tersebut berada di direktori yang sama dengan script Python Anda.")

# # Muat file CSS
# load_css('style.css')

# Import data
place = pd.read_csv('datakos.csv')
offset = 1
place.index += offset
place.index.name = 'No'

# Fungsi untuk menambahkan data kos
def tambah_data(place):
    st.markdown("<p style='color:black; font-size:22px;'><span style='font-size: 17px;'>➕</span> Tambah Data Kos</p>", unsafe_allow_html=True)
    # Form untuk menambahkan data kos
    nama_kos = st.text_input("Nama Kos")
    alamat_kos = st.text_input("Alamat Kos")
    jenis_kos = st.selectbox("Jenis Kos", place['Jenis Kos'].unique())
    harga_kos = st.text_input("Harga Kos")
    jarak_kos = st.text_input("Jarak (km):", "0.0")
    rawan_banjir = st.checkbox("Rawan Banjir")
    fasilitas_kos = st.text_area("Fasilitas Kos")
    keamanan = st.radio("Keamanan", ["Sangat Aman", "Cukup Aman", "Kurang Aman"])
    kebersihan = st.radio("Kebersihan", ["Sangat Bersih", "Cukup Bersih", "Kurang Bersih"])
    rating_value = st.slider("Rating Pengguna", 1, 5, 3)

    # Tombol untuk menambahkan data
    if st.button("Tambahkan Data"):
        new_data_place = {
            'Nama Kos': [nama_kos],
            'Alamat Kos': [alamat_kos],
            'Jenis Kos': [jenis_kos],
            'Harga Kos': [harga_kos],
            'Jarak': [jarak_kos],
            'Rawan Banjir': ['Iya' if rawan_banjir else 'Tidak'],
            'Fasilitas Kos': [fasilitas_kos],
            'Keamanan': [keamanan],
            'Kebersihan': [kebersihan],
            'Rating': [rating_value]
        }
        place = pd.concat([place, pd.DataFrame(new_data_place)], ignore_index=True)

        # Simpan DataFrame place yang diperbarui ke file CSV
        place.to_csv('datakos.csv', index=False)
        st.success("Data berhasil ditambahkan ✔️")

        # Menampilkan data yang baru ditambahkan
        st.write("Data Kos Yang Baru Ditambahkan :")
        st.dataframe(pd.DataFrame(new_data_place))

# Fungsi untuk mengedit data kos
def edit_data(place):
    st.markdown("<p style='color:black; font-size:22px;'><span style='font-size: 20px;'>🖉</span> Edit Data Kos</p>", unsafe_allow_html=True)

    # Pilihan kos yang akan diedit
    selected_kos = st.selectbox("Pilih Kos", place['Nama Kos'])

    # Temukan data kos yang dipilih
    selected_data = place[place['Nama Kos'] == selected_kos].iloc[0]

    # Menampilkan data kos yang akan diedit
    st.write(f'<span style="color: blue;">Data Kos Yang Akan Diedit ➡ {selected_kos}</span>', unsafe_allow_html=True)
    st.dataframe(selected_data)

    # Form untuk mengedit data kos
    harga_kos_edit = st.text_input("Harga Kos", selected_data['Harga Kos'])
    jarak_kos_edit = st.text_input("Jarak (km):", selected_data['Jarak'])
    rawan_banjir_edit = st.checkbox("Rawan Banjir", selected_data['Rawan Banjir'] == 'Iya')
    fasilitas_kos_edit = st.text_area("Fasilitas Kos", selected_data['Fasilitas Kos'])
    keamanan_edit = st.radio("Keamanan", ["Sangat Aman", "Cukup Aman", "Kurang Aman"], index=["Sangat Aman", "Cukup Aman", "Kurang Aman"].index(selected_data['Keamanan']))
    kebersihan_edit = st.radio("Kebersihan", ["Sangat Bersih", "Cukup Bersih", "Kurang Bersih"], index=["Sangat Bersih", "Cukup Bersih", "Kurang Bersih"].index(selected_data['Kebersihan']))
    rating_value_edit = st.slider("Rating Pengguna", 1, 5, selected_data['Rating'])

    # Tombol untuk menyimpan perubahan
    if st.button("Simpan Perubahan"):
        
        # Perbarui data kos yang dipilih
        place.loc[place['Nama Kos'] == selected_kos, 'Harga Kos'] = harga_kos_edit
        place.loc[place['Nama Kos'] == selected_kos, 'Jarak'] = jarak_kos_edit
        place.loc[place['Nama Kos'] == selected_kos, 'Rawan Banjir'] = 'Iya' if rawan_banjir_edit else 'Tidak'
        place.loc[place['Nama Kos'] == selected_kos, 'Fasilitas Kos'] = fasilitas_kos_edit
        place.loc[place['Nama Kos'] == selected_kos, 'Keamanan'] = keamanan_edit
        place.loc[place['Nama Kos'] == selected_kos, 'Kebersihan'] = kebersihan_edit
        place.loc[place['Nama Kos'] == selected_kos, 'Rating'] = rating_value_edit

        # Simpan DataFrame place yang diperbarui ke file CSV
        place.to_csv('datakos.csv', index=False)
        st.success("Perubahan berhasil disimpan ✔️")

def hapus_data(place):
    st.markdown("<p style='color:black; font-size:22px;'><span style='font-size: 16px;'>🗑️</span> Hapus Data Kos</p>", unsafe_allow_html=True)

    # Pilih kos yang akan dihapus
    selected_kos = st.selectbox("Pilih Kos", place['Nama Kos'])

    # Tampilkan data kos yang akan dihapus
    selected_data = place[place['Nama Kos'] == selected_kos].iloc[0]

    # Tampilkan data kos yang akan dihapus
    st.write(f'<span style="color: blue;">Data Kos Yang Akan Dihapus ➡ {selected_kos}</span>', unsafe_allow_html=True)
    st.dataframe(selected_data)

    # Tombol untuk menghapus data
    if st.button("Hapus Data"):
        # Hapus data kos yang dipilih
        place = place[place['Nama Kos'] != selected_kos]

        # Simpan DataFrame place yang diperbarui ke file CSV
        place.to_csv('datakos.csv', index=False)

        st.success("Data berhasil dihapus ✔️")

# Sidebar Navigation
with st.sidebar:
    nav = option_menu(
        menu_title="Menu",
        options=["Beranda", "Data Kos", "Sistem Rekomendasi", "Admin"],
        icons=["house", "grid", "search", "person-fill-gear"],
        menu_icon="list",
        default_index=0,
        styles={
            "container": {"background-color": "#F9F7F7", "padding": "10px"},
            "icon": {"color": "#F36F18", "cursor": "pointer"},
            "nav-link-selected": {"background-color": "#3F72AF"},
        }
    )

if nav == "Beranda":
    st.title("Beranda")
    st.markdown("""
<style>
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.welcome-text {
  font-size: 22px;
  font-weight: bold;
  background: -webkit-linear-gradient(45deg, #007bff, #00d4ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: fadeInUp 2s ease-in-out;
}
</style>
<h5 class="welcome-text">Selamat Datang, temukan kos terbaik dan terdekat untukmu.</h5>
""", unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

# Kotak Harga Kos dengan Gradien Hijau
    with col1:
        st.markdown(f"""
        <div style='
            background-image: linear-gradient(to right, #00b09b, #96c93d);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            height: 150px;
            display: flex;
            flex-direction: column;
            justify-content: center;'>
            <span style='font-size: 24px;'>💰</span>
            <b style='font-size: 16px;'>HARGA KOS</b>
            <span style='font-size: 14px;'>Rp 300.000 - 1.800.000</span>
        </div>
        """, unsafe_allow_html=True)

    # KOTAK JUMLAH KOS DENGAN GRADIEN BIRU (SUDAH DIPERBARUI)
    with col2:
        st.markdown(f"""
        <div style='
            background-image: linear-gradient(to right, #4e54c8, #8f94fb);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            height: 150px;
            display: flex;
            flex-direction: column;
            justify-content: center;'>
            <span style='font-size: 24px;'>🏚️</span>
            <b style='font-size: 16px;'>JUMLAH TEMPAT KOS</b>
            <span style='font-size: 14px;'>203 Unit</span>
        </div>
        """, unsafe_allow_html=True)

    # KOTAK JARAK KOS DENGAN GRADIEN ORANYE (SUDAH DIPERBARUI)
    with col3:
        st.markdown(f"""
        <div style='
            background-image: linear-gradient(to right, #ff8c00, #ffc837);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            height: 150px;
            display: flex;
            flex-direction: column;
            justify-content: center;'>
            <span style='font-size: 24px;'>🗺️</span>
            <b style='font-size: 16px;'>JARAK DARI KAMPUS</b>
            <span style='font-size: 14px;'>0Km - 7Km</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Mengatur ukuran dan warna teks
    st.markdown("<p style='font-size: 24px; color: black;'>📊 Visualisasi Info Tempat Kos</p>", unsafe_allow_html=True)
    selected_chart = st.selectbox("PILIH", ["Jenis Kos", "Jarak Kos", "Harga Kos"])

    #Untuk Jenis Kos
    if selected_chart == "Jenis Kos":
        fig_jenis_kos = px.histogram(place, x='Jenis Kos', color_discrete_sequence=['orange'])
        fig_jenis_kos.update_traces(marker_line_color='black', marker_line_width=1.5, opacity=0.8)
        fig_jenis_kos.update_layout(
    title_text="Distribusi Jenis Kos",
    title_font=dict(size=18, color='#1f4068'),
    showlegend=False)
        fig_jenis_kos.update_yaxes(title_text='Jumlah Kos (unit)')
        st.plotly_chart(fig_jenis_kos)
    
    # Untuk Jarak Kos (diganti dari Rating Kos)
    elif selected_chart == "Jarak Kos":
        fig_jarak = px.histogram(place, x='Jarak', title='Distribusi Jarak Tempat Kos', color_discrete_sequence=px.colors.qualitative.Set3)
        fig_jarak.update_traces(marker_line_color='black', marker_line_width=1.5, opacity=0.8)
        fig_jarak.update_layout(
            title_font=dict(size=18, color='#1f4068'),
            showlegend=False)
        fig_jarak.update_yaxes(title_text='Jumlah Kos (unit)')
        st.plotly_chart(fig_jarak)

    #Untuk Harga Kos
    elif selected_chart == "Harga Kos":
        fig_harga_kos = px.pie(place, names='Harga Kos', title='Distribusi Harga Tempat Kos')
        fig_harga_kos.update_traces(marker_line_color='black', marker_line_width=1.5, opacity=0.8)
        st.plotly_chart(fig_harga_kos)

# Bagian Data Kos
elif nav == "Data Kos":
    st.title("Data Kos")
    # st.markdown("Jelajahi, saring, dan urutkan semua data kos yang tersedia di dalam sistem.")

    # Salin dataframe untuk menghindari modifikasi data asli saat filtering
    df_filtered = place.copy()

    # Pastikan kolom Harga dan Jarak adalah numerik untuk filtering
    df_filtered['Harga Kos'] = pd.to_numeric(df_filtered['Harga Kos'], errors='coerce').fillna(0)
    df_filtered['Jarak'] = pd.to_numeric(df_filtered['Jarak'], errors='coerce').fillna(0)
    
    # --- Filter dan Pencarian Interaktif ---
    with st.expander("🔍 **Filter & Pencarian Lanjutan**"):
        col1, col2 = st.columns([2, 2])
        
        with col1:
            # Filter Pencarian berdasarkan Nama
            search_query = st.text_input("Cari Nama Kos", placeholder="Ketik nama kos...")
            if search_query:
                df_filtered = df_filtered[df_filtered['Nama Kos'].str.contains(search_query, case=False, na=False)]
        
        with col2:
            # Filter berdasarkan Jenis Kos
            unique_jenis = place['Jenis Kos'].unique().tolist()
            jenis_filter = st.multiselect("Saring Jenis Kos", options=unique_jenis, default=unique_jenis)
            df_filtered = df_filtered[df_filtered['Jenis Kos'].isin(jenis_filter)]

        # Filter Rentang Harga
        min_harga, max_harga = int(df_filtered['Harga Kos'].min()), int(df_filtered['Harga Kos'].max())
        harga_range = st.slider(
            "Saring Rentang Harga (Rp)",
            min_value=min_harga,
            max_value=max_harga,
            value=(min_harga, max_harga)
        )
        df_filtered = df_filtered[df_filtered['Harga Kos'].between(harga_range[0], harga_range[1])]

    # st.markdown("---")
    
    # --- Kontrol Halaman (Pagination) ---
    col_pag1, col_pag2, col_pag3 = st.columns([0.4, 0.4, 0.2])
    
    with col_pag1:
        page_size = st.selectbox("Data per Halaman:", options=[5, 10, 20, 50], index=1)
    
    total_data = len(df_filtered)
    total_pages = max(1, (total_data + page_size - 1) // page_size)
    
    with col_pag2:
        page_number = st.number_input("Halaman:", min_value=1, max_value=total_pages, value=1)
        
    with col_pag3:
        st.metric("Total Data", f"{total_data}")


    # Menghitung index data yang akan ditampilkan sesuai halaman
    start_index = (page_number - 1) * page_size
    end_index = start_index + page_size
    paginated_data = df_filtered.iloc[start_index:end_index]

    # --- Tampilan Data Interaktif ---
    # Menggunakan st.data_editor agar pengguna bisa mengurutkan kolom
    st.data_editor(
        paginated_data,
        use_container_width=True,
        hide_index=True,
        # Menonaktifkan editor karena kita hanya ingin menampilkan data di sini
        disabled=True 
    )

    st.caption(f"Menampilkan {len(paginated_data)} dari {total_data} hasil. Halaman {page_number} dari {total_pages}.")

# Bagian Admin
elif nav == "Admin":

    # --- CSS KUSTOM UNTUK HALAMAN ADMIN (VERSI RAPI) ---
    st.markdown("""
    <style>
    /* Judul Halaman Admin */
    .admin-title {
        text-align: center;
        font-weight: bold;
        color: #1f4068;
        margin-bottom: 20px;
    }

    /* Sub-judul */
    .admin-subtitle {
        text-align: center;
        color: #007bff;
        margin-bottom: 30px;
    }

    /* Container untuk form login */
    div[data-testid="stForm"] > div:first-child {
        background-image: linear-gradient(to right, #4e54c8, #8f94fb);
        border-radius: 15px;
        padding: 30px;
        box-shadow: 0 8px 16px 0 rgba(0,0,0,0.15);
    }

    /* Mengubah warna dan gaya label "Username" dan "Password" */
    div[data-testid="stForm"] label {
        color: rgba(255, 255, 255, 0.9);
        font-weight: 500;
        font-size: 14px;
    }

    /* --- PERBAIKAN UTAMA ADA DI SINI --- */

    /* Menargetkan kontainer dari setiap input field (termasuk ikon mata) */
    div[data-testid="stTextInput"] > div {
        background-color: white; /* Latar belakang putih untuk seluruh area */
        border-radius: 8px;
    }

    /* Membuat input field di dalamnya transparan agar warna kontainer terlihat */
    div[data-testid="stTextInput"] input {
        background-color: transparent;
        color: #212529; /* Warna teks ketikan menjadi hitam */
        border: none; /* Menghapus border bawaan input */
    }
    
    /* Mengubah warna ikon mata agar terlihat di latar putih */
    div[data-testid="stTextInput"] button svg {
        fill: #4e54c8; /* Mengubah warna ikon mata menjadi biru */
    }

    /* --- AKHIR DARI PERBAIKAN --- */

    /* Mengubah tampilan tombol Login */
    div[data-testid="stForm"] button[kind="primary"] {
        width: 100%;
        margin-top: 15px;
        background-color: white;
        color: #4e54c8;
        font-weight: bold;
        border: none;
        transition: background-color 0.3s ease, color 0.3s ease;
    }
    
    /* Efek hover untuk tombol Login */
    div[data-testid="stForm"] button[kind="primary"]:hover {
        background-color: #f0f2f6;
        color: #3F72AF;
    }
    </style>
    """, unsafe_allow_html=True)
    # ------------------------------------

    # Fungsi untuk menampilkan form login (disederhanakan)
    def display_login_form():
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username Anda")
            password = st.text_input("Password", type="password", placeholder="Masukkan password Anda")
            submitted = st.form_submit_button("Login")

            if submitted:
                username_admin = "agustian"
                password_admin = "agus8"
                if username == username_admin and password == password_admin:
                    st.session_state["logged_in"] = True
                    st.session_state["username"] = username
                    st.success("Login berhasil!")
                    st.rerun()
                else:
                    st.error("Username atau Password salah")

    # Fungsi untuk menampilkan konten admin
    def display_admin_content():
        st.success(f"Login berhasil! Selamat datang, **{st.session_state['username']}** 😉")
        submenu_admin = st.radio(
            "Admin Menu", 
            ["Tambah Data", "Edit Data", "Hapus Data"],
            horizontal=True,
            label_visibility="collapsed"
        )
        if submenu_admin == "Tambah Data":
            tambah_data(place)
        elif submenu_admin == "Edit Data":
            edit_data(place)
        elif submenu_admin == "Hapus Data":
            hapus_data(place)

        if st.button("Logout"):
            del st.session_state["logged_in"]
            del st.session_state["username"]
            st.rerun()

    # Logika utama: Cek status login
    if "logged_in" not in st.session_state or not st.session_state["logged_in"]:
        col1, col2, col3 = st.columns([1, 1.5, 1])
        with col2:
            st.markdown("<h1 class='admin-title'>Halaman Admin</h1>", unsafe_allow_html=True)
            st.markdown("<p class='admin-subtitle'>Masukkan akun Anda untuk melanjutkan</p>", unsafe_allow_html=True)
            display_login_form()
    else:
        display_admin_content()

# Bagian Sistem Rekomendasi (Collaborative Filtering)
elif nav == "Sistem Rekomendasi":
    
    # --- Peningkatan Performa: Muat model sekali saja menggunakan cache ---
    @st.cache_resource
    def load_model():
        try:
            with open('datakos_model.sav', 'rb') as file:
                model = pickle.load(file)
            return model
        except FileNotFoundError:
            return None

    model = load_model()

    if model is None:
        st.error("Model 'datakos_model.sav' tidak ditemukan. Pastikan file model ada di direktori yang sama.")
        st.stop()

    # --- Tampilan Utama ---
    st.title("Cari Tempat Kos")
    st.markdown("""
<style>
@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.welcome-text {
  font-size: 22px;
  font-weight: bold;
  background: -webkit-linear-gradient(45deg, #007bff, #00d4ff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: fadeInUp 2s ease-in-out;
}
</style>
<h5 class="welcome-text">Masukkan Kriteria Yang Ingin Anda Cari</h5>
""", unsafe_allow_html=True)

    # Pastikan kolom untuk slider adalah numerik
    df_rec = place.copy()
    df_rec['Harga Kos'] = pd.to_numeric(df_rec['Harga Kos'], errors='coerce').fillna(0)
    df_rec['Jarak'] = pd.to_numeric(df_rec['Jarak'], errors='coerce').fillna(0)

    # --- Form Input Kriteria ---
    with st.form("kriteria_pencarian"):
        col1, col2 = st.columns([1, 1])
        with col1:
            jenis_kos = st.selectbox("Pilih Jenis Kos", df_rec['Jenis Kos'].unique(), help="Pilih jenis kos yang Anda inginkan (Pria/Wanita/Campur).")
        
        with col2:
            # Menggunakan number_input untuk kontrol harga yang lebih baik
            max_harga = int(df_rec['Harga Kos'].max())
            harga_kos = st.number_input("Harga Maksimal per Bulan (Rp)", min_value=0, max_value=max_harga, step=50000, help="Tentukan anggaran maksimal Anda per bulan.")
        
        # Menggunakan slider untuk input jarak yang interaktif
        max_jarak = float(df_rec['Jarak'].max())
        jarak = st.slider("Jarak Maksimal dari Kampus (km)", min_value=0.0, max_value=max_jarak, value=max_jarak, step=0.1, help="Geser untuk menentukan jarak terjauh dari kampus.")
        
        # Tombol submit di dalam form
        submitted = st.form_submit_button("Cari")

    # --- Logika dan Tampilan Hasil ---
    if submitted:
        with st.spinner('Mencarikan kos terbaik untukmu...'):
            # Filter data berdasarkan input pengguna
            tempat_terfilter = df_rec[
                (df_rec['Jenis Kos'] == jenis_kos) & 
                (df_rec['Harga Kos'] <= harga_kos) & 
                (df_rec['Jarak'] <= jarak)
            ]

            if not tempat_terfilter.empty:
                # Proses prediksi rating
                tempat_rekomendasi = []
                for index, baris in tempat_terfilter.iterrows():
                    # NOTE: Penggunaan model.predict disesuaikan dengan fitur saat training
                    # Asumsi model dilatih dengan userID='Jenis Kos', itemID='Harga Kos'
                    prediksi = model.predict(uid=baris['Jenis Kos'], iid=baris['Harga Kos'])
                    
                    baris_dict = baris.to_dict()
                    baris_dict['Rating Prediksi'] = prediksi.est
                    tempat_rekomendasi.append(baris_dict)
                
                rekomendasi_df = pd.DataFrame(tempat_rekomendasi).sort_values(by='Rating Prediksi', ascending=False)
                top_rekomendasi_df = rekomendasi_df.head(4).reset_index(drop=True)

                st.success(f"🎉 Berhasil! Kami menemukan {len(top_rekomendasi_df)} rekomendasi terbaik untukmu.")
                st.subheader("Hasil Rekomendasi Teratas")

                # Tampilan hasil dalam format kartu (card)
                for index, row in top_rekomendasi_df.iterrows():
                    # Format rating bintang
                    rating_val = row['Rating Prediksi']
                    rating_bintang = "★" * int(round(rating_val)) + "☆" * (5 - int(round(rating_val)))

                    with st.expander(f"Rekomendasi {index + 1}: **{row['Nama Kos']}**"):
                        col1, col2 = st.columns(2)
                        with col1:
                            st.write(f"**💰 Harga:** Rp {row['Harga Kos']:,.0f}/bulan")
                            st.write(f"**🏍️ Jarak:** {row['Jarak']} Km")
                            st.write(f"**🏠 Jenis Kos:** {row['Jenis Kos']}")
                            st.write(f"**⭐ Rating:** <span style='color:orange;'>{rating_bintang}</span> ({rating_val:.2f})", unsafe_allow_html=True)

                        with col2:
                            st.write(f"**🔐 Keamanan:** {row['Keamanan']}")
                            st.write(f"**🧹 Kebersihan:** {row['Kebersihan']}")
                            st.write(f"**🌧️ Rawan Banjir:** {row['Rawan Banjir']}")
                        
                        st.markdown("**🛏️ Fasilitas Utama:**")
                        fasilitas_list = [f.strip() for f in str(row['Fasilitas Kos']).split(',')]
                        fasilitas_display = " • ".join(fasilitas_list[:4]) # Tampilkan 4 fasilitas pertama
                        st.info(fasilitas_display)

                        if st.button("Lihat di Peta", key=f"peta_{index}"):
                             st.map(pd.DataFrame({'lat': [0.026], 'lon': [109.342]}), zoom=14) # Ganti dengan data lat/lon asli
            else:
                st.warning("😕 Maaf, tidak ada tempat kos yang sesuai dengan preferensi Anda. Coba ubah kriteria pencarian.")