# DuyguAI V3.0

## Derin Öğrenme Tabanlı Duygu Analizi ve
## Psikolojik Destek Chatbotu

DuyguAI, Türkçe metinlerde duygu analizi yapan
ve belirlenen duygulara göre destekleyici
yanıtlar sunan akademik bir sohbet robotudur.

### 1. Projenin Amacı

Türkçe doğal dil işleme ve derin öğrenme
tekniklerinden yararlanarak kullanıcıların
ifade ettiği duyguları analiz etmek ve
uygun destekleyici yanıtlar sunmak.

### 2. Kullanılan Teknolojiler

- Python
- PyTorch
- Hugging Face Transformers
- BERTurk
- BiLSTM
- CNN-LSTM
- Chainlit
- Pandas
- NumPy
- Scikit-learn

### 3. Veri Seti

Veri kaynağı:

nihalenc/turkish-8class-emotion-dataset

Toplam geçerli örnek: 42.757

Eğitim: 29.929
Doğrulama: 6.414
Orijinal test: 6.414
Benzerlik filtreli test: 5.798

### 4. Duygu Sınıfları

- Mutluluk
- Üzüntü
- Korku
- Öfke
- Minnet
- Pişmanlık
- Şaşkınlık
- İğrenme

### 5. Model Performansları

| Model | Test Doğruluğu | Macro F1 |
|---|---:|---:|
| BiLSTM | %80,43 | %80,54 |
| CNN-LSTM | %79,40 | %79,49 |
| BERTurk | %86,25 | %86,24 |

Benzerlik filtreli test sonuçları:

| Model | Doğruluk | Macro F1 |
|---|---:|---:|
| BiLSTM | %78,63 | %78,98 |
| CNN-LSTM | %77,49 | %77,80 |
| BERTurk | %84,89 | %85,04 |

BERTurk, doğrulama kümesindeki Macro F1
performansına göre seçilmiştir.

### 6. Hibrit Duygu Analizi

DuyguAI V3.0, BERTurk modelini açık duygu
ifadelerine yönelik sınırlı dilsel kurallarla
birlikte kullanmaktadır.

24 örnekten oluşan geliştirme testinde:

- BERTurk: 19 doğru sonuç (%79,17)
- Hibrit sistem: 23 doğru sonuç (%95,83)
- Özel durum testleri: 18/18
- Entegrasyon testleri: 45/45

Bu geliştirme testi bağımsız bir model
başarı ölçümü değildir.

### 7. Sistem Özellikleri

- Türkçe sohbet arayüzü
- Sekiz duygu sınıfı
- Hibrit duygu analizi
- 64 hazır yanıt
- 39 güvenlik kuralı
- Belirsizlik yönetimi
- Oturum içi konuşma bağlamı
- Kişisel veri koruma kuralları
- Koyu ve açık tema
- Yerel CPU üzerinde model çıkarımı

### 8. Windows Kurulumu

Gereksinimler:

- Windows
- Python 3.12
- İlk kurulum için internet bağlantısı
- Yeterli RAM ve disk alanı

Kurulum adımları:

1. ZIP dosyasını bir klasöre çıkarın.
2. INSTALL.bat dosyasını çalıştırın.
3. Kurulumun tamamlanmasını bekleyin.
4. RUN_DUYGUAI.bat dosyasını çalıştırın.
5. Tarayıcı açıldığında giriş bilgilerini kullanın.

E-posta:

demo@duyguai.com

Şifre:

Programın komut ekranında oluşturulur.

Uygulama adresi:

http://127.0.0.1:8000

İlk kurulumdan sonra model çıkarımı için
harici bir yapay zekâ API'si gerekmez.

Windows uyumluluğu ayrıca doğrulanmalıdır.

### 9. Örnek Kullanım

Kullanıcı:

Bugün kendimi çok üzgün hissediyorum.

DuyguAI:

Bu durum senin için zor olabilir.
İstersen seni en çok etkileyen şeyi
konuşabiliriz.

İfade edilen duygu: Üzüntü

Analiz yöntemi: Açık duygu ifadesi

### 10. Güvenlik ve Araştırma Sınırlamaları

DuyguAI akademik bir prototiptir.

Profesyonel psikolojik destek, tıbbi teşhis,
tedavi veya acil yardım hizmeti değildir.

Klinik doğrulama yapılmamıştır.

Güvenlik kuralları tüm riskli ifadeleri
tespit etmeyi garanti etmez.

Bağımsız güvenlik değerlendirmesi ve uzman
yanıt değerlendirmesi tamamlanmamıştır.

Veri setinin lisansı doğrulanmamıştır.

Yalnızca kontrollü akademik gösterimlerde,
kurgusal örneklerle kullanılmalıdır.

Genel kullanıma sunulması onaylanmamıştır.

Acil tehlike durumunda Türkiye'de 112 aranmalıdır.

---

DuyguAI V3.0
Derin Öğrenme Akademik Projesi
2026


## GitHub Kaynak Kod Paketi

Bu GitHub deposu projenin kaynak kodlarını,
eğitim not defterlerini, güvenlik modüllerini
ve Chainlit sohbet arayüzünü içermektedir.

Eğitilmiş model ağırlıkları ve ham veri seti,
lisans ve dağıtım sınırlamaları nedeniyle
bu depoya dahil edilmemiştir.

Uygulamanın çalıştırılması için eğitilmiş
BERTurk model dosyalarının ayrıca
hazırlanması gerekmektedir.

GitHub:
https://github.com/ngoom/DuyguAI
