import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit.components.v1 as components
import os

# --- SAYFA AYARLARI VE CSS ---
st.set_page_config(page_title="Veri Madenciliği Sunumu", layout="wide", initial_sidebar_state="collapsed")

# --- KLAVYE YÖN TUŞLARI İÇİN JAVASCRIPT HİLESİ ---
components.html(
    """
    <script>
    const doc = window.parent.document;
    doc.addEventListener('keydown', function(e) {
        if (e.key === 'ArrowRight') {
            const buttons = Array.from(doc.querySelectorAll('button'));
            const nextBtn = buttons.find(b => b.innerText.includes('Sonraki Slayt'));
            if (nextBtn) nextBtn.click();
        } else if (e.key === 'ArrowLeft') {
            const buttons = Array.from(doc.querySelectorAll('button'));
            const prevBtn = buttons.find(b => b.innerText.includes('Önceki Slayt'));
            if (prevBtn) prevBtn.click();
        }
    });
    </script>
    """,
    height=0,
    width=0,
)

# --- LOKAL RESİM GÖSTERME MOTORU ---
def lokal_resim_goster(dosya_adi, aciklama, width=None):
    yol = os.path.join("resimler", dosya_adi)
    if os.path.exists(yol):
        st.image(yol, caption=aciklama, use_container_width=True if width is None else False, width=width)
    else:
        st.warning(f"⚠️ Görsel Bulunamadı: Lütfen 'resimler' klasörü içine '{dosya_adi}' dosyasını ekleyin.")

# --- VERİ YÜKLEME VE TEMİZLEME ---
@st.cache_data
def load_data():
    df = pd.read_csv('BİB-208 TÜRK MUTFAĞI PROJE TABLOSU - Sayfa1.csv')
    df.columns = df.columns.str.strip()
    df.dropna(subset=['YAŞ', 'BÖLGE', 'CİNSİYET'], inplace=True)
    df['YAŞ'] = pd.to_numeric(df['YAŞ'], errors='coerce')
    
    df['YAŞ GRUBU_Genç (18-25)'] = ((df['YAŞ'] >= 18) & (df['YAŞ'] <= 25)).astype(int)
    df['YAŞ GRUBU_Orta Yaş (26-40)'] = ((df['YAŞ'] > 25) & (df['YAŞ'] <= 40)).astype(int)
    df['YAŞ GRUBU_İleri Yaş (40+)'] = (df['YAŞ'] > 40).astype(int)
    
    yemek_sutunlari = [col for col in df.columns[5:] if 'Unnamed' not in col and 'YAŞ GRUBU' not in col]
    for col in yemek_sutunlari:
         df[col] = pd.to_numeric(df[col], errors='coerce')
         
    kategorik_df = pd.get_dummies(df[['BÖLGE', 'CİNSİYET']], drop_first=False)
    yas_kategorileri = df[['YAŞ GRUBU_Genç (18-25)', 'YAŞ GRUBU_Orta Yaş (26-40)', 'YAŞ GRUBU_İleri Yaş (40+)']]
    
    analiz_df = pd.concat([yas_kategorileri, kategorik_df, df[yemek_sutunlari]], axis=1)
    demo_cols = kategorik_df.columns.tolist() + yas_kategorileri.columns.tolist()
    
    return df, analiz_df, demo_cols, yemek_sutunlari

df, analiz_df, demo_cols, food_cols = load_data()
corr_matrix = analiz_df.corr(method='pearson')
food_corr_matrix = df[food_cols].corr(method='pearson')

# --- SLAYT NAVİGASYONU (26 Sayfa) ---
sayfalar = [
    "1. 🎓 Kapak: Proje Sunumu", "2. 👨‍💻 Araştırma Kapsamı", "3. 🎯 Problem Tanımı", "4. ❓ Algoritma Tercihi",
    "5. 📐 Pearson Matematiği", "6. 🗂️ Veri Seti Anatomisi", "7. 🧹 Veri Standardizasyonu", "8. 🔢 Boyut İndirgeme",
    "9. 🇹🇷 Bölgesel İzdüşüm: İç Anadolu", "10. 🌊 Bölgesel İzdüşüm: Karadeniz", "11. 🏛️ Bölgesel İzdüşüm: Ege", "12. ☀️ Makro Bölge Analizleri",
    "13. 👨 Maskülen Tüketim Eğilimleri", "14. 👩 Feminen Tüketim Eğilimleri", "15. 👶 Z Kuşağı ve Hızlı Tüketim", "16. 👴 Geleneksel Damak (İleri Yaş)",
    "17. 🌯 Gastronomik Çekim: Sokak Lezzetleri", "18. 🥦 Dışlananlar: Zeytinyağlılar", "19. 🥩 Kümelenme: Kebap Kültürü", "20. 💡 Sosyo-Algoritmik Sonuçlar",
    "21. 🛠️ UYGULAMA 1: İnteraktif Isı Haritası", "22. 🛠️ UYGULAMA 2: Tavsiye Motoru", "23. 🛠️ UYGULAMA 3: Otomatik Kazıyıcı", 
    "24. 🛠️ UYGULAMA 4: A/B Testi", "25. 🛠️ UYGULAMA 5: Profil Kahini", "26. 🛠️ UYGULAMA 6: Aykırı Değer Avcısı"
]

if 'page_idx' not in st.session_state:
    st.session_state.page_idx = 0

st.sidebar.title("📊 Sunum Kontrol")
secilen_sayfa = st.sidebar.selectbox("Geçerli Slayt:", sayfalar, index=st.session_state.page_idx)
st.session_state.page_idx = sayfalar.index(secilen_sayfa)

def prev_page():
    if st.session_state.page_idx > 0: st.session_state.page_idx -= 1
def next_page():
    if st.session_state.page_idx < len(sayfalar) - 1: st.session_state.page_idx += 1

# ================== SLAYT İÇERİKLERİ ==================
sayfa = sayfalar[st.session_state.page_idx]

if sayfa == "1. 🎓 Kapak: Proje Sunumu":
    st.markdown("<h1 style='text-align: center; color: #1f77b4; font-size: 3.5rem; margin-bottom: 0;'>Veri Madenciliği</h1>", unsafe_allow_html=True)
    st.markdown("<h2 style='text-align: center; color: #ff7f0e; margin-top: 10px;'>Türk Mutfağı Tüketici Eğilimleri ve Sosyo-Demografik Analizi</h2>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<h3 style='text-align: center;'>Ankara Üniversitesi<br>Bilgisayar Bilimleri Bölümü</h3>", unsafe_allow_html=True)
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Efsanevi Profil Kartları Tasarımı
    col_bos1, col_selcuk, col_arda, col_bos2 = st.columns([1.5, 2, 2, 1.5])
    
    with col_selcuk:
        lokal_resim_goster("selcuk.jpg", "Araştırmacı Geliştirici", width=250)
        st.markdown("<h4 style='text-align: center; color: #333;'>Selçuk Salbaş</h4>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size: 1.1rem; color: #666;'>Öğrenci No: 25050688</p>", unsafe_allow_html=True)
        
    with col_arda:
        lokal_resim_goster("arda.jpeg", "Araştırmacı Geliştirici", width=250)
        st.markdown("<h4 style='text-align: center; color: #333;'>Arda Taş</h4>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; font-size: 1.1rem; color: #666;'>Öğrenci No: 24050239</p>", unsafe_allow_html=True)

elif sayfa == "2. 👨‍💻 Araştırma Kapsamı":
    st.title("Araştırmanın Kapsamı ve Veri Uzayı")
    st.markdown("""
    Bu disiplinlerarası çalışmada, geniş katılımlı bir anket veritabanı üzerinden elde edilen veriler, modern **Veri Madenciliği (Data Mining)** prensipleri ışığında incelenmiştir.
    Amacımız sadece ortalamaları bulmak değil, büyük veri yığınları arasında insan gözüyle fark edilemeyen istatistiksel paternleri (örüntüleri) keşfetmektir.
    """)
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric(label="👥 Gözlem Sayısı (N)", value=f"{len(df)} Birey", delta="Yüksek Güvenilirlik")
    c2.metric(label="🍽️ Değişken Uzayı", value="50 Gastronomik Öğe", delta="Geniş Matris")
    c3.metric(label="⚙️ Korelasyon Modeli", value="Pearson Algoritması", delta="Doğrusal Uyum")

elif sayfa == "3. 🎯 Problem Tanımı":
    st.title("Kültürel Gastronominin Algoritmik İzdüşümü")
    st.write("Veri bilimi dünyasında, karmaşık rakam yığınlarının ardında yatan sosyolojik hikayeleri deşifre etmek temel bir hedeftir. Çalışmamızın çıkış noktası şu temel problematiktir:")
    
    st.warning("❓ **Temel Araştırma Sorunsalı:** Bireylerin doğup büyüdükleri coğrafi lokasyonlar, biyolojik cinsiyetleri ve içinde bulundukları jenerasyon (yaş grubu), onların damak tatlarını matematiksel olarak modellenebilir bir kesinlikle etkiliyor mu?")
    st.info("💡 **Araştırma Hipotezi:** Eğer ortada köklü bir kültürel aktarım veya biyolojik bir yatkınlık varsa, bu durum istatistiksel algoritmalarla (özellikle korelasyon katsayılarıyla) kesin ve net olarak ispatlanabilir olmalıdır.")

elif sayfa == "4. ❓ Algoritma Tercihi":
    st.title("Metodolojik Çerçeve: Neden Pearson Korelasyonu?")
    st.markdown("""
    Modelimizin inşasında literatürdeki farklı ilişki tespit algoritmaları değerlendirilmiş olup, mimari tercihimiz şu gerekçelere dayandırılmıştır:
    
    * ❌ **K-En Yakın Komşu (KNN):** Temelde bir sınıflandırma (classification) algoritmasıdır. Araştırmamızın doğası gereği amacımız bireyleri kategorize etmek değil, değişkenler arası bağın şiddetini ölçmektir.
    * ❌ **Kosinüs Benzerliği:** Vektörel yönelimlere odaklanan ve genellikle Doğal Dil İşleme (NLP) projelerinde tercih edilen bir yöntemdir. 1'den 5'e artan sayısal anket verilerinde, puan artışının büyüklük (magnitude) etkisini filtrelemede yetersiz kalabilir.
    * ✅ **Pearson Korelasyonu:** İki sürekli (nicel) değişken arasındaki doğrusal ilişkinin yönünü ve büyüklüğünü ölçen en optimal istatistiksel araçtır. "Yaş arttıkça, belirli bir yemeğin puanı da artıyor mu?" sorusunun en keskin matematiksel yanıtını sağlar.
    """)

elif sayfa == "5. 📐 Pearson Matematiği":
    st.title("Algoritmanın Matematiksel Temelleri")
    st.markdown("Sistemimizin arka planında çalışan ve verileri anlamlandıran Pearson Korelasyon Katsayısı (r) denklemi aşağıda sunulmuştur:")
    st.latex(r"r = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum (x_i - \bar{x})^2 \sum (y_i - \bar{y})^2}}")
    st.markdown("### Katsayı Değerlerinin İstatistiksel Çevirisi:")
    st.success("📈 **+1.00 (Mükemmel Pozitif Uyum):** İki değişken tam bir senkronizasyonla hareket eder. A artarken B de kusursuz bir şekilde artar.")
    st.error("📉 **-1.00 (Mükemmel Negatif Uyum):** İki değişken tamamen zıt kutuplardadır. A artarken B kesin ve keskin bir düşüş yaşar.")
    st.info("⚪ **0.00 (Sıfır Korelasyon):** Değişkenler arasında hiçbir doğrusal bağ veya istatistiksel anlamlılık yoktur.")

elif sayfa == "6. 🗂️ Veri Seti Anatomisi":
    st.title("🗂️ Veri Setinin Yapısal Anatomisi")
    st.markdown("Projemizin temelini oluşturan veri külliyatı, salt bir rakamlar yığınından ibaret değildir. Her bir satır, benzersiz bir bireyin sosyo-kültürel mutfak mirasını temsil etmektedir.")
    st.info("📌 **Kapsamlı Veri Matrisi:** Aşağıdaki tablo, katılımcıların demografik öznitelikleriyle gastronomi tercihlerinin kesiştiği ham veri uzayının (raw data space) bir projeksiyonudur.")
    st.dataframe(df.head(6), use_container_width=True)

elif sayfa == "7. 🧹 Veri Standardizasyonu":
    st.title("Veri Temizleme ve Standardizasyon Aşamaları")
    st.markdown("### 🛠️ Veri Madenciliğinin Görünmez Kahramanı: Preprocessing")
    st.write("Veri bilimindeki o meşhur **'Çöp giren çöp çıkar' (Garbage In, Garbage Out)** paradigması gereği, ham verimizin analiz öncesi sterilize edilmesi gerekmiştir.")
    
    col1, col2 = st.columns(2)
    with col1:
        st.error("⚠️ Karşılaşılan Veri Anomalileri:")
        st.markdown("- Eksik veya girilmemiş profil verileri (Null/NaN değerler).")
        st.markdown("- İstatistiksel işleme girmesi imkansız olan 'Fikri Yok' gibi geçersiz metin (string) girişleri.")
    with col2:
        st.success("⚙️ Uygulanan Çözüm Algoritmaları:")
        st.markdown("- Pandas `dropna()` fonksiyonu ile defolu satırlar veri uzayından izole edilmiştir.")
        st.markdown("- `pd.to_numeric(errors='coerce')` metodu ile hatalı karakterler yakalanıp istatistiksel formata (float/int) zorlanmıştır.")

elif sayfa == "8. 🔢 Boyut İndirgeme":
    st.title("Öznitelik Dönüşümü: One-Hot Encoding")
    st.markdown("Pearson algoritması, doğası gereği 'İç Anadolu' veya 'Erkek' gibi sözel (kategorik) verileri işleyemez. Bu problemi aşmak için **One-Hot Encoding** tekniğiyle bir dönüşüm matrisi yarattık.")
    st.info("**Kukla Değişken (Dummy Variable) Mantığı:** Her bir kategori için yeni bir boyut (sütun) açılarak veriler ikili (binary) sisteme indirgenmiştir.")
    st.code("""
# Algoritmanın Arka Planındaki Dönüşüm Mantığı:
Birey_A = { "Bölge_İç_Anadolu": 1, "Bölge_Ege": 0 } # İç Anadolulu Katılımcı
Birey_B = { "Bölge_İç_Anadolu": 0, "Bölge_Ege": 1 } # Egeli Katılımcı
    """, language="python")
    st.write("Bu stratejik hamle, algoritmanın kategorik varyasyonları matematiksel bir düzlemde pürüzsüzce karşılaştırmasına olanak tanımıştır.")

elif sayfa == "9. 🇹🇷 Bölgesel İzdüşüm: İç Anadolu":
    st.title("Bölgesel Keşifler: İç Anadolu'nun Gastronomik Retleri")
    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("Veri setimizin İç Anadolu segmenti analiz edildiğinde, karasal iklimin damak tadı üzerindeki o baskın etkisi tüm çıplaklığıyla ortaya çıkmıştır.")
        st.error("📉 Enginar Yemeği ile Keskin Negatif Korelasyon (r = -0.23)")
        st.markdown("> *Modelin Çıkarımı: Algoritma matriste 'İç Anadolu' sütununu 1 (True) olarak gördüğü anda, Zeytinyağlı Enginar yemeğine verilen puanın hızla düşüş eğilimine girdiğini istatistiksel bir kesinlikle tespit etmiştir.*")
    with col2:
        lokal_resim_goster("enginar.jpg", "Karasal İklimin Reddettiği Lezzet: Enginar")

elif sayfa == "10. 🌊 Bölgesel İzdüşüm: Karadeniz":
    st.title("Bölgesel Keşifler: Karadeniz ve Deniz Ürünleri")
    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("Bir makine öğrenmesi veya veri madenciliği modelinin en büyük sınavı, gerçek hayatla olan bağını kanıtlayabilmesidir. Karadeniz verisi, kurduğumuz bu modelin ne kadar sağlıklı çalıştığının adeta bir kanıtı (validation) niteliğindedir.")
        st.success("📈 Hamsi Puanlarında Görülen Maksimum Pozitif İvmelenme")
        st.markdown("Katılımcının bölgesinin Karadeniz olması durumu ile Hamsi yemeğinin aldığı puanlar arasında, veri uzayındaki en kararlı pozitif korelasyonlardan biri gözlemlenmiştir.")
    with col2:
        lokal_resim_goster("hamsi.jpg", "Bölgesel Aidiyetin Zirvesi: Hamsi")

elif sayfa == "11. 🏛️ Bölgesel İzdüşüm: Ege":
    st.title("Ege Bölgesi'nin Kültürel Kırılımı")
    st.markdown("Diğer bölgelerde sistematik olarak düşük puanlanıp veri setinde 'dışlanan' zeytinyağlılar, Ege bölgesinin filtrelerine girildiğinde dramatik bir kırılma yaşamaktadır.")
    st.info("İç Anadolu'da negatif r katsayısına sahip Pırasa, Ispanak ve Mücver gibi bitkisel bazlı yemekler; algoritma Ege bölgesini hesapladığında hızla pozitif korelasyon eksenine geçiş yapmaktadır. Bu durum, coğrafyanın damak üzerindeki tahakkümünü doğrular niteliktedir.")

elif sayfa == "12. ☀️ Makro Bölge Analizleri":
    st.title("Akdeniz ve Doğu Anadolu Profillemesi")
    st.write("Doğu Anadolu'dan veri setimize katılan bireylerin puanlama davranışları incelendiğinde **Cağ Kebabı ve Ciğer** gibi yüksek kalorili/ağır et yemeklerinin korelasyon zirvesine oturduğu görülürken; Akdeniz bölgesine inildiğinde **Tantuni** ile kurulan bağın istatistiksel olarak öne çıktığı saptanmıştır.")

elif sayfa == "13. 👨 Maskülen Tüketim Eğilimleri":
    st.title("Cinsiyet Değişkeni: Maskülen Tüketim Modeli")
    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("Veri setinde biyolojik cinsiyet değişkeninin ('Cinsiyet_Erkek' = 1) davranışsal eğilimleri analiz edildiğinde, yüksek hayvansal yağ içeren sokak lezzetleri ve sakatat türlerine karşı bariz bir yatkınlık saptanmıştır.")
        st.success("🔥 Kokoreç Tüketiminde Yüksek Pozitif Korelasyon (r=0.25)")
        st.markdown("Bu sonuçlar, erkek cinsiyeti ile sakatat tüketimi arasında veri madenciliği algoritmamızın tespit ettiği en organik bağlardan birini oluşturmaktadır.")
    with col2:
        lokal_resim_goster("kokorec.jpg", "Maskülen Eğilimin Zirvesi: Kokoreç")

elif sayfa == "14. 👩 Feminen Tüketim Eğilimleri":
    st.title("Cinsiyet Değişkeni: Feminen Tüketim Modeli")
    st.markdown("Kadın katılımcıların ('Cinsiyet_Kadın' = 1) verileri, maskülen verilerin aksine tamamen farklı bir istatistiksel kümelenme sergilemiştir. Sakatat tüketimiyle net ve sert bir negatif korelasyonları bulunurken, hafif sebze yemeklerinde ivmelenme görülür.")
    st.success("✅ Güçlü Pozitif Korelasyonlar: Mücver (r=0.22), Yeşil Fasülye (r=0.19)")
    st.error("❌ Keskin Negatif Korelasyonlar: Kokoreç (r=-0.25), Ciğer (r=-0.23)")

elif sayfa == "15. 👶 Z Kuşağı ve Hızlı Tüketim":
    st.title("18-25 Yaş Grubu: Öğrenci Dinamikleri ve Hız")
    st.markdown("Üniversite öğrenci kitlesini kapsayan Genç yaş grubunda yemek tercihlerini yönlendiren yegane faktörlerin **pratiklik ve ekonomik erişilebilirlik** olduğu algoritmamız tarafından da doğrulanmıştır.")
    st.info("📌 Makarna, Tavuk Döner ve Tavuk Sote gibi hazırlık süresi kısa yemekler bu demografik grupta ciddi pozitif korelasyonlara sahiptir. İlginç olan ise; yaş bağımsız değişkeni arttıkça, bu yemeklerin bağımlı puanlarının dramatik bir çöküş yaşamasıdır.")

elif sayfa == "16. 👴 Geleneksel Damak (İleri Yaş)":
    st.title("40 Yaş Üstü: Geleneksel Tüketime Dönüş")
    st.markdown("Kullanıcıların yaşı ilerledikçe (40 yaş ve üzeri sınırına gelindiğinde), Fast-Food kültürüyle olan tüm doğrusal bağların koparıldığı ve geleneksel tencere/sebze yemeklerine sert bir dönüş yapıldığı tespit edilmiştir.")
    st.success("👴 İleri Yaş Grubunun Zirveleri: Hamsi (r=0.27) ve Pırasa (r=0.18)")

elif sayfa == "17. 🌯 Gastronomik Çekim: Sokak Lezzetleri":
    st.title("Gastronomik Çekim Kuvveti: Kokoreç & Tantuni")
    st.markdown("Araştırmamızın bu evresinde insan faktörünü denklemden çıkarıp, salt **yemeklerin birbiriyle olan Pearson korelasyonunu** mercek altına aldık.")
    st.warning("⚡ **Tantuni ve Kokoreç Arasında Beklenmedik Bağıntı (r=0.47)**")
    st.markdown("Ankette Kokoreç maddesine 5 puan veren bir katılımcının, Tantuni maddesine de 5 puan verme eğilimi istatistiksel bir zorunluluk gibi hareket etmektedir. Bu durum, *Sokak Lezzeti Kültürünün* birbirinden ayrılmaz bir bütün olduğunu kanıtlar.")

elif sayfa == "18. 🥦 Dışlananlar: Zeytinyağlılar":
    st.title("Vaka İncelemesi: Dışlanan Zeytinyağlılar")
    st.markdown("Karnabahar, Kereviz ve Ispanak; makro veri setimizin genel ortalamasında en alt sırada kalan 'dışlanmış' varyasyonlardır. Fakat veri kümesini cinsiyet (Kadın) veya coğrafya (Ege) ekseninde yeniden modellediğimizde, Pearson katsayısının aniden yön değiştirdiği ve pozitif ivmelendiği harika bir istatistiksel kırılma saptanmıştır.")

elif sayfa == "19. 🥩 Kümelenme: Kebap Kültürü":
    st.title("Ürün Tabanlı Kümelenme: İskender ve Et Döner")
    col1, col2 = st.columns([2,1])
    with col1:
        st.markdown("İskender ile Et Döner arasındaki ilişki, **r=0.53** katsayısıyla projemizin tüm zamanların korelasyon rekorunu elinde tutmaktadır.")
        st.write("Bilgisayar algoritmamız bu iki yemeğin içerik olarak aynı etten yapıldığını doğal olarak bilmiyordu. Yalnızca yüzlerce insanın bu ikiliye her defasında senkronize puanlar vermesini analiz ederek, bu iki verinin 'kardeş düğümler' olduğunu kusursuz bir zekayla tespit etmiştir.")
    with col2:
        lokal_resim_goster("iskender.jpg", "Veri Matrisinin Zirvesi: İskender Kebap")

elif sayfa == "20. 💡 Sosyo-Algoritmik Sonuçlar":
    st.title("Sosyo-Algoritmik Genel Çıkarımlar")
    st.markdown("""
    Bu titiz çalışmanın sonucunda veri biliminin, salt rakamlardan öte toplum psikolojisini de nasıl hatasız okuyabildiğini kanıtladık:
    1. 📌 **Kültürel Kodların Kalıcılığı:** Bireylerin doğdukları bölgenin kültürel kodları, yıllar geçse de damak tatlarındaki matematiksel örüntüyü değiştirmemektedir.
    2. 📌 **Biyolojik Değişken:** Cinsiyet (Gender), özellikle hayvansal protein ve yağ tüketimindeki yönelimlerde kesin bir ayırıcı (discriminator) faktördür.
    3. 📌 **Matematiksel Şeffaflık:** İnsan beyninin binlerce satırlık bir Excel tablosunda asla yakalayamayacağı o derin sosyal ilişkiler ağı, Pearson algoritması sayesinde saniyeler içinde kanıtlanabilir, şeffaf bir modele dönüşmüştür.
    """)

elif sayfa == "21. 🛠️ UYGULAMA 1: İnteraktif Isı Haritası":
    st.title("🛠️ Uygulama 1: İnteraktif Isı Haritası (Heatmap)")
    st.markdown("**🔍 Modelin Amacı:** Seçilen demografik profillerle hedef yemek gruplarını çok boyutlu bir matris üzerinde çarpıştırır. Mavi tonlar pozitif uyumu (sevgiyi), kırmızı tonlar ise negatif uyumu (nefreti) görsel bir şölene dönüştürür.")
    col1, col2 = st.columns(2)
    with col1:
        sec_demo = st.multiselect("Demografik Profil Seçiniz", demo_cols, default=['YAŞ GRUBU_İleri Yaş (40+)', 'CİNSİYET_Erkek', 'BÖLGE_İç Anadolu'])
    with col2:
        sec_yemek = st.multiselect("Test Edilecek Gastronomik Öğeler", food_cols, default=['Kokoreç', 'Enginar Yemeği', 'Tavuk Döner', 'Mücver'])
    if sec_demo and sec_yemek:
        alt_matris = corr_matrix.loc[sec_demo, sec_yemek]
        fig = px.imshow(alt_matris, text_auto=".2f", aspect="auto", color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
        st.plotly_chart(fig, use_container_width=True)

elif sayfa == "22. 🛠️ UYGULAMA 2: Tavsiye Motoru":
    st.title("🛠️ Uygulama 2: AI Yemeksepeti Tavsiye Sistemi")
    st.markdown("**🔍 Modelin Amacı:** E-ticaret platformlarının 'Bunu Alanlar Şunu Da Aldı' (Item-Based Collaborative Filtering) yaklaşımının tam bir simülasyonu. Sistem, kullanıcının seçtiği ana yemeğe istatistiksel olarak en yakın r katsayısına sahip diğer öğeleri bularak kusursuz çapraz satış (cross-selling) önerileri oluşturur.")
    favori = st.selectbox("Sepete Eklenen Referans Yemek:", food_cols)
    oneriler = food_corr_matrix[favori].sort_values(ascending=False).iloc[1:4]
    
    st.write(f"🛒 Sepetteki Öğe: **{favori}**. Algoritmanın Çapraz Satış Önerileri:")
    c1, c2, c3 = st.columns(3)
    c1.success(f"🥇 1. Algoritmik Öneri: {oneriler.index[0]} \n\n (Bağıntı: r={oneriler.iloc[0]:.2f})")
    c2.info(f"🥈 2. Algoritmik Öneri: {oneriler.index[1]} \n\n (Bağıntı: r={oneriler.iloc[1]:.2f})")
    c3.warning(f"🥉 3. Algoritmik Öneri: {oneriler.index[2]} \n\n (Bağıntı: r={oneriler.iloc[2]:.2f})")

elif sayfa == "23. 🛠️ UYGULAMA 3: Otomatik Kazıyıcı":
    st.title("🛠️ Uygulama 3: Otomatik Patern (Örüntü) Kazıyıcı")
    st.markdown("**🔍 Modelin Amacı:** Veri setinin tümünü saniyeler içinde tarayarak, hiçbir filtreye gerek kalmadan sistemdeki 'En Yüksek' ve 'En Düşük' korelasyon değerlerini otonom bir şekilde listeler. Bilinmeyeni bulmak için yazılmış bir makine öğrenmesi rutinidir.")
    
    melted = corr_matrix.loc[demo_cols, food_cols].reset_index().melt(id_vars='index', var_name='Yemek', value_name='r Katsayısı').dropna()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("😍 Maksimum Pozitif Paternler")
        st.dataframe(melted.sort_values(by='r Katsayısı', ascending=False).head(10), use_container_width=True)
    with col2:
        st.subheader("🤢 Maksimum Negatif Paternler")
        st.dataframe(melted.sort_values(by='r Katsayısı', ascending=True).head(10), use_container_width=True)

elif sayfa == "24. 🛠️ UYGULAMA 4: A/B Testi":
    st.title("🛠️ Uygulama 4: A/B Karşılaştırma Analizi")
    st.markdown("**🔍 Modelin Amacı:** İki farklı verinin (Yemek A ve Yemek B), seçilen bir gruplama kriteri (Örn: Cinsiyet) üzerinden dağılımlarını histogramik olarak karşılaştırır. Özellikle hedef kitle bazlı pazarlama ve ürün optimizasyonu testleri için kurgulanmıştır.")
    y1 = st.selectbox("A Sınıfı Değişken (Yemek 1)", food_cols, index=food_cols.index('Mantı') if 'Mantı' in food_cols else 0)
    y2 = st.selectbox("B Sınıfı Değişken (Yemek 2)", food_cols, index=food_cols.index('İskender') if 'İskender' in food_cols else 1)
    kriter = st.radio("Varyans (Gruplama) Kriteri:", ["CİNSİYET", "BÖLGE"])
    
    ortalama_df = df.groupby(kriter)[[y1, y2]].mean().reset_index()
    fig = px.bar(ortalama_df, x=kriter, y=[y1, y2], barmode='group', title=f"{kriter} Varyansına Göre A/B Puan Dağılımı")
    st.plotly_chart(fig, use_container_width=True)

elif sayfa == "25. 🛠️ UYGULAMA 5: Profil Kahini":
    st.title("🛠️ Uygulama 5: Ağırlıklı Tahmin Modeli (Predictive AI)")
    st.markdown("**🔍 Modelin Amacı:** Sisteme girilen demografik özniteliklerin (Cinsiyet ve Bölge) geçmiş korelasyon ağırlıklarını matematiksel olarak toplayarak, yepyeni bir kullanıcı için en optimal beslenme kombinasyonunu tahmin (predict) eden bir yapay zeka taslağıdır.")
    
    col1, col2 = st.columns(2)
    u_cinsiyet = col1.selectbox("Kullanıcı Cinsiyet Parametresi:", ["Erkek", "Kadın"])
    u_bolge = col2.selectbox("Kullanıcı Coğrafi Parametresi:", df['BÖLGE'].dropna().unique())
    
    if st.button("🔮 Tahminsel (Predictive) Analizi Başlat"):
        puanlar = corr_matrix.loc[f"CİNSİYET_{u_cinsiyet}", food_cols] + corr_matrix.loc[f"BÖLGE_{u_bolge}", food_cols]
        en_iyiler = puanlar.sort_values(ascending=False).head(3)
        st.success("Tebrikler! Tarihsel paternler kullanılarak profiliniz çözümlendi. İstatistiksel favorileriniz:")
        for i, (yemek, puan) in enumerate(en_iyiler.items(), 1):
            st.write(f"**{i}. {yemek}** *(Model Uyum Ağırlığı: {puan:.2f})*")

elif sayfa == "26. 🛠️ UYGULAMA 6: Aykırı Değer Avcısı":
    st.title("🛠️ Uygulama 6: Aykırı Değer (Outlier) Tespit Algoritması")
    st.markdown("**🔍 Modelin Amacı:** Veri biliminde sadece çoğunluğun yığılımı değil, normların dışına çıkan marjinal verilerin (Outlier) keşfi de hayati önem taşır. Bu Boxplot grafiği, standart sapmanın ötesine geçen istisnai damak zevklerini tespit etmek üzere dizayn edilmiştir.")
    
    secilen_outlier_yemek = st.selectbox("Varyansı İncelenecek Değişken:", food_cols, index=food_cols.index('İskender') if 'İskender' in food_cols else 0)
    fig_out = px.box(df, x="CİNSİYET", y=secilen_outlier_yemek, points="all", title=f"{secilen_outlier_yemek} Değişkeninin Noktasal Dağılım Uzayı", color="CİNSİYET")
    st.plotly_chart(fig_out, use_container_width=True)

# --- SLAYT İLERİ/GERİ BUTONLARI ---
st.markdown("---")
b_col1, b_col2, b_col3 = st.columns([1,5,1])
with b_col1: st.button("⬅️ Önceki Slayt", on_click=prev_page, use_container_width=True)
with b_col3: st.button("Sonraki Slayt ➡️", on_click=next_page, use_container_width=True)