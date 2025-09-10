import streamlit as st
import joblib
import numpy as np
import pymysql
import pandas as pd
import time

# --- Konfigurasi Halaman ---
st.set_page_config(
    page_title="Prediksi Diabetes",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Load Model ---
# Memuat model Random Forest yang sudah dilatih sebelumnya
@st.cache_resource
def load_model():
    try:
        model = joblib.load('random_forest_model.pkl')  # cukup kasih path
        return model
    except FileNotFoundError:
        st.error("File 'random_forest_model.pkl' tidak ditemukan.")
        return None
    except Exception as e:
        st.error(f"Gagal load model: {e}")
        return None

model = load_model()

# --- Fungsi Database ---
@st.cache_resource
def init_db_connection():
    """ Menginisialisasi koneksi ke database dan membuat database/tabel jika belum ada. """
    try:
        db = pymysql.connect(
            host="127.0.0.1",
            user="root",
            password="",  # ganti jika ada password
            database="diabetes_model",
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return db
    except pymysql.MySQLError as err:
        # cek kode error
        if err.args[0] == 1049:  # database tidak ada
            st.warning("Database 'diabetes_model' tidak ditemukan. Mencoba membuatnya...")
            try:
                db_setup = pymysql.connect(host="127.0.0.1", user="root", password="")
                cursor_setup = db_setup.cursor()
                cursor_setup.execute("CREATE DATABASE diabetes_model")
                db_setup.commit()
                cursor_setup.close()
                db_setup.close()
                st.success("Database 'diabetes_model' berhasil dibuat.")
                time.sleep(1)

                # koneksi ulang ke database baru
                db = pymysql.connect(
                    host="127.0.0.1",
                    user="root",
                    password="",
                    database="diabetes_model",
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )

                # eksekusi script SQL untuk tabel awal
                with db.cursor() as cursor:
                    with open('diabetes_data.sql', 'r') as f:
                        sql_script = f.read()
                        for statement in sql_script.split(';'):
                            if statement.strip():
                                cursor.execute(statement)
                db.commit()
                st.success("Tabel 'diabetes_data' berhasil dibuat dan diisi data awal.")
                st.rerun()
            except pymysql.MySQLError as e:
                st.error(f"Gagal membuat atau mengisi database: {e}")
                st.stop()
        else:
            st.error(f"Error koneksi ke database: {err}")
            st.stop()

# Menggunakan cache data untuk query agar tidak selalu query ke DB jika input tidak berubah
@st.cache_data(ttl=60) # Cache data selama 60 detik
def get_data(_db_conn):
    """ Mengambil semua data dari tabel diabetes_data. """
    cursor = _db_conn.cursor()
    cursor.execute("SELECT * FROM diabetes_data ORDER BY id DESC")
    data = cursor.fetchall()
    cursor.close()
    return data

def insert_data(db_conn, features, outcome):
    """ Memasukkan data baru ke dalam tabel. """
    cursor = db_conn.cursor()
    sql = """INSERT INTO diabetes_data 
             (Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age, Outcome) 
             VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
    val = tuple(features + [outcome])
    cursor.execute(sql, val)
    db_conn.commit()
    cursor.close()
    st.cache_data.clear() # Membersihkan cache agar data baru muncul

def delete_data(db_conn, record_id):
    """ Menghapus data dari tabel berdasarkan ID. """
    cursor = db_conn.cursor()
    sql = "DELETE FROM diabetes_data WHERE id = %s"
    cursor.execute(sql, (record_id,))
    db_conn.commit()
    cursor.close()
    st.cache_data.clear() # Membersihkan cache agar data yang dihapus hilang

# --- UI Aplikasi ---
db_conn = init_db_connection()

st.title("🩸 Aplikasi Prediksi Diabetes")
st.markdown("Gunakan panel di sebelah kiri untuk memasukkan data pasien dan melihat hasil prediksi.")

# --- Sidebar untuk Input Data ---
st.sidebar.header("Masukkan Data Pasien")
with st.sidebar.form("prediction_form"):
    pregnancies = st.number_input("Jumlah Kehamilan (Pregnancies)", min_value=0, max_value=20, step=1)
    glucose = st.number_input("Kadar Glukosa (Glucose)", min_value=0, max_value=300, step=1)
    blood_pressure = st.number_input("Tekanan Darah (Blood Pressure)", min_value=0, max_value=150, step=1)
    skin_thickness = st.number_input("Ketebalan Kulit (Skin Thickness)", min_value=0, max_value=100, step=1)
    insulin = st.number_input("Kadar Insulin", min_value=0, max_value=1000, step=1)
    bmi = st.number_input("Indeks Massa Tubuh (BMI)", min_value=0.0, max_value=70.0, step=0.1, format="%.1f")
    dpf = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=2.5, step=0.001, format="%.3f")
    age = st.number_input("Usia (Age)", min_value=0, max_value=120, step=1)
    
    submit_button = st.form_submit_button(label='Prediksi Sekarang')

# --- Logika Prediksi dan Penyimpanan Data ---
if submit_button and model:
    features = [pregnancies, glucose, blood_pressure, skin_thickness, insulin, bmi, dpf, age]
    final_features = [np.array(features)]
    
    with st.spinner('Melakukan prediksi...'):
        time.sleep(1)
        prediction = model.predict(final_features)
        outcome = int(prediction[0])
    # Menampilkan hasil prediksi di halaman utama
    st.subheader("Hasil Prediksi")
    if outcome == 1:
        st.error('Pasien **POSITIF** terdeteksi memiliki risiko diabetes.')
    else:
        st.success('Pasien **NEGATIF** terdeteksi memiliki risiko diabetes.')
    
    # Menyimpan data ke database
    try:
        insert_data(db_conn, features, outcome)
    except Exception as e:
        st.error(f"Gagal menyimpan data ke database: {e}")

# --- Tampilkan Tabel Riwayat ---
st.header("Riwayat Data Prediksi")
try:
    all_data = get_data(db_conn)
    if all_data:
        # Menggunakan Pandas DataFrame untuk tampilan yang lebih baik
        df = pd.DataFrame(all_data, columns=['ID', 'Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI', 'DPF', 'Age', 'Outcome'])
        
        # Mengganti nilai 0/1 dengan teks
        df['Outcome'] = df['Outcome'].apply(lambda x: 'Positif' if x == 1 else 'Negatif')
        
        st.dataframe(df, use_container_width=True)

        # Fitur untuk menghapus data
        st.subheader("Hapus Data Riwayat")
        ids_to_delete = df['ID'].tolist()
        id_to_delete = st.selectbox("Pilih ID data yang ingin dihapus:", ids_to_delete)
        
        if st.button("Hapus Data"):
            try:
                delete_data(db_conn, id_to_delete)
                st.success(f"Data dengan ID {id_to_delete} berhasil dihapus.")
                time.sleep(1) # Jeda agar pesan terlihat
                st.rerun() # Muat ulang halaman untuk memperbarui tabel
            except Exception as e:
                st.error(f"Gagal menghapus data: {e}")
    else:
        st.info("Belum ada data riwayat yang tersimpan.")
except Exception as e:
    st.error(f"Tidak dapat mengambil data dari database: {e}")