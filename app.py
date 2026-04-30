import streamlit as st

st.set_page_config(page_title="Prediksi Panen Bawang Merah", layout="centered")
st.title("🌾 Kalkulator Prediksi Panen Bawang Merah")
st.markdown("Khusus Pengepul - Hitung harga beli dari petani & estimasi susut")

# ========== SIDEBAR INPUT ==========
st.sidebar.header("📋 Data Lahan & Tanaman")

luas = st.sidebar.number_input("Luas lahan (m²)", min_value=1.0, value=510.15)
panjang_total = st.sidebar.number_input("Panjang total lahan (m)", min_value=1.0, value=96.89)
jml_papan = st.sidebar.number_input("Jumlah papan tanam", min_value=1, value=9)

st.sidebar.subheader("🌱 Pola Tanam per Papan")
lebar_papan_cm = st.sidebar.number_input("Lebar papan (cm)", min_value=10, value=50, step=5)
tanaman_horizontal = st.sidebar.number_input("Jumlah tanaman HORIZONTAL per papan", min_value=1, value=5, step=1)
jarak_vertikal_cm = st.sidebar.number_input("Jarak VERTIKAL antar tanaman (cm)", min_value=5, value=20, step=5)

jarak_horizontal = lebar_papan_cm / tanaman_horizontal
st.sidebar.caption(f"*Jarak horizontal = {lebar_papan_cm}cm ÷ {tanaman_horizontal} tanaman = {jarak_horizontal:.1f} cm*")

st.sidebar.subheader("📊 Data Sampel")
jml_rumpun_sampel = st.sidebar.number_input("Jumlah rumpun dalam sampel", min_value=1, value=50, step=10)
berat_sampel_kg = st.sidebar.number_input("Berat sampel (kg bawang segar)", min_value=0.1, value=1.0, step=0.1)

st.sidebar.subheader("🧅 Data Benih")
berat_benih = st.sidebar.number_input("Berat benih (kg)", min_value=1.0, value=70.0)
rasio_min = st.sidebar.number_input("Rasio hasil:benih (min)", min_value=5, value=15)
rasio_max = st.sidebar.number_input("Rasio hasil:benih (max)", min_value=5, value=20)

st.sidebar.subheader("📉 Susut (Penyusutan)")
susut_sortir = st.sidebar.slider("Susut sortir (buang cacat/busuk)", 0, 30, 8, 5)
susut_kering = st.sidebar.slider("Susut kering angin", 0, 30, 12, 5)
susut_bersih = st.sidebar.slider("Susut bersih (akar/daun)", 0, 20, 3, 5)
susut_perjalanan = st.sidebar.slider("Susut perjalanan", 0, 20, 5, 5)

st.sidebar.subheader("💰 Harga")
harga_pasar = st.sidebar.number_input("Harga jual di pasar (Rp/kg)", min_value=1000, value=32000)

st.sidebar.subheader("💰 Pengepul")
metode_beli = st.sidebar.selectbox("Metode harga beli", ["Manual", "Persentase dari pasar", "Keuntungan tetap per kg"])

if metode_beli == "Manual":
    harga_beli = st.sidebar.number_input("Harga beli dari petani (Rp/kg)", min_value=1000, value=25000)
    untung_per_kg = harga_pasar - harga_beli
elif metode_beli == "Persentase dari pasar":
    persen = st.sidebar.slider("Persentase untuk petani (%)", 50, 90, 70)
    harga_beli = int(harga_pasar * persen / 100)
    untung_per_kg = harga_pasar - harga_beli
else:
    untung_target = st.sidebar.number_input("Target untung (Rp/kg)", min_value=500, value=2000, step=500)
    harga_beli = harga_pasar - untung_target
    untung_per_kg = untung_target

# ========== PILIHAN MODE PREDIKSI DI SIDEBAR ==========
st.sidebar.subheader("⚙️ Mode Prediksi Panen")
mode_prediksi = st.sidebar.selectbox(
    "Pilih metode:",
    ["Berdasarkan Sampel Rumpun Saja", 
     "Berdasarkan Rasio Benih Saja", 
     "Kombinasi (40% Sampel + 60% Benih)"]
)

hitung = st.sidebar.button("🔍 Hitung", type="primary")

# ========== FUNGSI HITUNG SUSUT ==========
def hitung_susut(berat_awal, sortir, kering, bersih, perjalanan):
    after_sortir = berat_awal * (1 - sortir/100)
    after_kering = after_sortir * (1 - kering/100)
    after_bersih = after_kering * (1 - bersih/100)
    after_perjalanan = after_bersih * (1 - perjalanan/100)
    return {
        "setelah_sortir": after_sortir,
        "setelah_kering": after_kering,
        "setelah_bersih": after_bersih,
        "siap_jual": after_perjalanan,
        "total_susut_persen": (1 - after_perjalanan/berat_awal) * 100,
        "total_susut_kg": berat_awal - after_perjalanan
    }

# ========== PERHITUNGAN ==========
if hitung:
    jarak_v = jarak_vertikal_cm / 100

    # Populasi per papan
    panjang_per_papan = panjang_total / jml_papan
    jml_vertikal = int(panjang_per_papan / jarak_v)
    rumpun_per_papan = tanaman_horizontal * jml_vertikal
    total_rumpun = rumpun_per_papan * jml_papan

    # Metode sampel
    hasil_per_rumpun = berat_sampel_kg / jml_rumpun_sampel
    hasil_sampel = total_rumpun * hasil_per_rumpun

    # Metode benih
    hasil_benih_min = berat_benih * rasio_min
    hasil_benih_max = berat_benih * rasio_max
    hasil_benih_rata = (hasil_benih_min + hasil_benih_max) / 2

    # Prediksi berdasarkan mode yang dipilih
    if mode_prediksi == "Berdasarkan Sampel Rumpun Saja":
        prediksi_segar_kg = hasil_sampel
    elif mode_prediksi == "Berdasarkan Rasio Benih Saja":
        prediksi_segar_kg = hasil_benih_rata
    else:  # Kombinasi
        prediksi_segar_kg = (hasil_sampel * 0.4) + (hasil_benih_rata * 0.6)
    
    prediksi_segar_ton = prediksi_segar_kg / 1000

    # Hitung susut
    susut = hitung_susut(prediksi_segar_kg, susut_sortir, susut_kering, susut_bersih, susut_perjalanan)
    berat_siap_jual = susut["siap_jual"]

    # Keuangan
    modal = prediksi_segar_kg * harga_beli
    pendapatan = berat_siap_jual * harga_pasar
    total_untung = pendapatan - modal
    untung_real_per_kg_segar = total_untung / prediksi_segar_kg if prediksi_segar_kg > 0 else 0

    # ========== TAMPILAN ==========
    st.subheader("📊 Hasil Prediksi Panen Segar (dari lahan)")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Populasi", f"{total_rumpun:,} rumpun")
        st.caption(f"{jml_papan} papan × {tanaman_horizontal} horizontal × {jml_vertikal} vertikal")
    with col2:
        st.metric("Metode Sampel", f"{hasil_sampel:,.0f} kg")
        st.caption(f"({berat_sampel_kg} kg / {jml_rumpun_sampel} rumpun → {hasil_per_rumpun*1000:.0f} gram/rumpun)")
    with col3:
        st.metric("Metode Benih", f"{hasil_benih_rata:,.0f} kg")
        st.caption(f"{berat_benih} kg benih × rasio {rasio_min}-{rasio_max}")
    
    st.info(f"✨ **Mode: {mode_prediksi} → {prediksi_segar_kg:,.0f} kg ({prediksi_segar_ton:.2f} ton)**")
    
    # Tabel Susut
    st.subheader("📉 Proses Susut (Penyusutan)")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Tahap**")
        st.write("🌿 Panen segar")
        st.write("🗑️ Sortir (buang cacat/busuk)")
        st.write("💨 Kering angin (7-10 hari)")
        st.write("🧹 Bersihkan akar/daun")
        st.write("🚚 Perjalanan ke pasar")
        st.write("---")
        st.write("✅ **Siap jual ke pasar**")
    
    with col_b:
        st.markdown("**Berat (kg)**")
        st.write(f"{prediksi_segar_kg:,.0f} kg")
        st.write(f"{susut['setelah_sortir']:,.0f} kg ({susut_sortir}% susut)")
        st.write(f"{susut['setelah_kering']:,.0f} kg ({susut_kering}% susut)")
        st.write(f"{susut['setelah_bersih']:,.0f} kg ({susut_bersih}% susut)")
        st.write(f"{susut['siap_jual']:,.0f} kg ({susut_perjalanan}% susut)")
        st.write("---")
        st.write(f"**{susut['siap_jual']:,.0f} kg**")
    
    st.caption(f"📉 Total susut: {susut['total_susut_persen']:.1f}% ({susut['total_susut_kg']:.0f} kg hilang)")
    
    # Keuangan Pengepul
    st.subheader("💰 Keuangan Pengepul (Realita setelah susut)")
    
    col_x, col_y, col_z = st.columns(3)
    with col_x:
        st.metric("Harga beli dari petani", f"Rp {harga_beli:,.0f}/kg")
        st.metric("Modal beli", f"Rp {modal:,.0f}")
    with col_y:
        st.metric("Harga jual ke pasar", f"Rp {harga_pasar:,.0f}/kg")
        st.metric("Pendapatan jual", f"Rp {pendapatan:,.0f}")
    with col_z:
        st.metric("Total keuntungan", f"Rp {total_untung:,.0f}")
        st.metric("Untung per kg segar", f"Rp {untung_real_per_kg_segar:,.0f}")
    
    if total_untung < 0:
        st.error(f"⚠️ **ANDA RUGI Rp {abs(total_untung):,.0f}**! Harga beli terlalu tinggi atau susut terlalu besar.")
    elif untung_real_per_kg_segar < 2000:
        st.warning(f"⚠️ Keuntungan hanya Rp {untung_real_per_kg_segar:,.0f}/kg segar. Risiko rugi jika susut lebih besar.")
    else:
        st.success(f"✅ Keuntungan aman: Rp {untung_real_per_kg_segar:,.0f}/kg segar")
    
    with st.expander("📐 Detail Perhitungan Lengkap"):
        st.write(f"**Parameter Lahan:**")
        st.write(f"- Luas lahan: {luas} m²")
        st.write(f"- Panjang total: {panjang_total} m")
        st.write(f"- Jumlah papan: {jml_papan}")
        st.write(f"- Lebar papan: {lebar_papan_cm} cm")
        st.write(f"- Tanaman horizontal per papan: {tanaman_horizontal}")
        st.write(f"- Jarak horizontal: {jarak_horizontal:.1f} cm")
        st.write(f"- Jarak vertikal: {jarak_vertikal_cm} cm")
        st.write(f"- Panjang per papan: {panjang_per_papan:.2f} m")
        st.write(f"- Tanaman vertikal per papan: {jml_vertikal}")
        st.write(f"- Rumpun per papan: {rumpun_per_papan}")
        st.write(f"- Total populasi: {total_rumpun:,} rumpun")
        
        st.write(f"\n**Keuntungan detail:**")
        st.write(f"- Beli {prediksi_segar_kg:.0f} kg segar × Rp {harga_beli:,} = Rp {modal:,}")
        st.write(f"- Jual {berat_siap_jual:.0f} kg (setelah susut) × Rp {harga_pasar:,} = Rp {pendapatan:,}")
        st.write(f"- Keuntungan = Rp {total_untung:,}")

else:
    st.info("👈 Masukkan data di sidebar, lalu klik 'Hitung'")
