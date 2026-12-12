# MCP Tabanlı Akıllı Stok ve Sipariş Yönetim Ajanı

BYM452 - Doğal Dil İşleme Projesi

## Projenin Amacı

Bu proje, doğal dil ile verilen kullanıcı isteklerini anlayarak ürün arama,
stok kontrolü, alternatif ürün önerme, tedarikçi karşılaştırma ve sipariş
yönetimi gerçekleştiren MCP tabanlı bir yapay zekâ ajanıdır.

Kullanıcılar teknik komutlara ihtiyaç duymadan doğal dil aracılığıyla
envanter işlemlerini gerçekleştirebilir. Sistem, sipariş işlemlerinde
bütçe, stok miktarı ve teslimat süresi gibi kısıtları değerlendirir
ve kullanıcı onayı olmadan sipariş oluşturmaz.

## Kullanılan Teknolojiler

- Python 3.11
- Google Gemini
- Model Context Protocol (MCP)
- FastMCP
- SQLite
- Streamlit
- Pandas
- OpenAI SDK
- Pytest

## Sistem Mimarisi

```mermaid
flowchart TD
    A[Kullanıcı] <--> B[Streamlit Arayüzü]
    B <--> C[AI Agent]
    C <--> D[Google Gemini]
    C <--> E[MCP Client]
    E <--> F[MCP Server]
    F <--> G[MCP Araçları]
    G <--> H[SQLite Veritabanı]
    B --> I[Performans Değerlendirme]
    I --> J[Test Sonuçları]
```

Kullanıcının doğal dil ile ilettiği istek AI Agent tarafından
değerlendirilir. Agent, uygun MCP araçlarını ve gerekli parametreleri
belirleyerek MCP Server üzerinden işlemleri gerçekleştirir.
Elde edilen sonuçlar kullanıcıya doğal dil ile sunulur.

## Proje Yapısı

```text
mcp-inventory-agent/
├── agent/              # AI Agent ve NLP işlemleri
├── server/             # MCP Server ve veritabanı işlemleri
├── data/               # SQLite veritabanı
├── ui/                 # Streamlit kullanıcı arayüzü
│   ├── components/     # Arayüz bileşenleri
│   ├── pages/          # Uygulama sayfaları
│   ├── services/       # Servis katmanı
│   ├── styles/         # CSS dosyaları
│   └── app.py
├── evaluation/         # Test senaryoları ve performans ölçümü
├── tests/              # Otomatik testler
├── .streamlit/         # Arayüz yapılandırması
├── .env.example
├── requirements.txt
├── requirements-ui.txt
└── README.md
```

## Kurulum

### 1. Projeyi indirme

```powershell
git clone https://github.com/bensuince/mcp-inventory-agent.git
cd mcp-inventory-agent
```

### 2. Sanal ortam oluşturma

Python 3.11 kurulu olmalıdır.

```powershell
py -3.11 -m venv .venv
```

### 3. Bağımlılıkları yükleme

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-ui.txt
```

### 4. Gemini API yapılandırması

```powershell
Copy-Item .env.example .env
```

Oluşturulan `.env` dosyasına Gemini API anahtarı eklenmelidir.

```env
GEMINI_API_KEY=your_api_key
LLM_MODEL=gemini-3.1-flash-lite
```

API anahtarı GitHub üzerinden paylaşılmamalıdır.

### 5. Veritabanını hazırlama

```powershell
.\.venv\Scripts\python.exe -m server.seed_data
```

Bu işlem örnek ürün, stok ve tedarikçi verilerini hazırlar.

## Uygulamayı Başlatma

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/app.py
```

Uygulamaya aşağıdaki adres üzerinden erişilebilir:

http://localhost:8501

MCP Server, Agent tarafından otomatik olarak başlatılır.
Arayüzü kullanmak için ayrıca MCP Server başlatılması gerekmez.

## Kullanıcı Arayüzü

### AI Asistan

- Doğal dil ile ürün ve stok sorgulama
- Konuşma geçmişi ve bağlam yönetimi
- Tedarikçi karşılaştırma
- Alternatif ürün önerileri
- Sipariş planlama
- Sipariş onaylama ve iptal etme

### Stok ve Envanter

- Toplam ürün ve stok istatistikleri
- Ürün arama ve filtreleme
- Kritik stok seviyelerinin görüntülenmesi
- Stok grafikleri
- Ürün detayları
- Tedarikçi teklifleri
- Alternatif ürünler

### Performans Değerlendirmesi

- Test senaryolarının görüntülenmesi
- Kategori bazlı filtreleme
- Performans metrikleri
- Test sonuçları ve grafikler

## MCP Araçları

| Araç | Açıklama |
|---|---|
| search_products | Ürün arama |
| find_alternatives | Alternatif ürün bulma |
| check_stock | Stok kontrolü |
| get_critical_stock | Kritik stok listesi |
| get_supplier_offers | Tedarikçi tekliflerini getirme |
| validate_order_plan | Sipariş planını doğrulama |
| create_order | Kullanıcı onayı ile sipariş oluşturma |
| get_order_status | Sipariş durumu sorgulama |

MCP Server, stdio transport kullanmaktadır.

Bağımsız olarak başlatmak için:

```powershell
.\.venv\Scripts\python.exe -m server.mcp_server
```

## AI Agent ve NLP

- Google Gemini LLM entegrasyonu
- Dinamik MCP araç keşfi ve araç seçimi
- Doğal dil üzerinden parametre çıkarımı
- Çok adımlı görev gerçekleştirme
- Konuşma hafızası ve bağlam yönetimi
- Parametre doğrulama ve hata yönetimi
- Sipariş planlama ve kullanıcı onayı
- Aynı bekleyen planın tekrar onaylanmasının engellenmesi

### Terminal Üzerinden Agent Kullanımı

```powershell
.\.venv\Scripts\python.exe -m agent.agent
```

### Python Üzerinden Agent Entegrasyonu

```python
import asyncio
from agent.agent import run_agent
from agent.state import AgentState

state = AgentState()

response = asyncio.run(
    run_agent("Laptop stok durumu nedir?", state)
)

print(response)
```

Konuşma hafızasının korunması için her kullanıcı oturumunda
aynı AgentState nesnesi kullanılmalıdır.

## Örnek Kullanıcı İstekleri

- Laptop ürününü bul.
- Elektronik kategorisindeki ürünleri listele.
- Depomuzda kaç adet laptop var?
- Kritik stoktaki ürünleri listele.
- Laptop için alternatif ürünleri göster.
- Laptop tedarikçilerini karşılaştır.
- En ucuz laptop tedarikçisini bul.
- TeknoMarket'ten 2 laptop sipariş etmek istiyorum.
  Bütçem 50000 TL, teslimat en fazla 5 gün.
- ONAYLA
- IPTAL
- 1 numaralı siparişimin durumu nedir?

## Sipariş Güvenliği

Sipariş işlemlerinde aşağıdaki süreç uygulanır:

1. Ürün ve tedarikçi bilgileri alınır.
2. Sipariş miktarı, bütçe ve teslimat koşulları belirlenir.
3. Sipariş planı doğrulanır.
4. Kullanıcı onayı beklenir.
5. Onaylanan sipariş koşulları yeniden doğrulanır.
6. Sipariş oluşturulur ve tedarikçi stoğu güncellenir.

Kullanıcı onayı olmadan sipariş oluşturulmaz.

## Otomatik Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Son başarılı otomatik test çalıştırmasının sonuçları:

| Test Grubu | Başarılı Test |
|---|---:|
| Backend ve MCP | 12/12 |
| AI Agent | 8/8 |
| Evaluation Metrics | 6/6 |
| Evaluation Service | 7/7 |
| Evaluation Scorer | 27/27 |
| Evaluation Runner | 14/14 |
| Toplam | 74/74 |

Otomatik testler sistem bileşenlerini doğrular.
Gerçek LLM performansı ayrıca değerlendirilmiştir.

## Performans Değerlendirmesi

Sistem, gerçek Gemini modeli kullanılarak 20 farklı test
senaryosu üzerinden değerlendirilmiştir.

Testler izole veritabanlarında gerçekleştirilerek ana
veritabanının değiştirilmesi önlenmektedir.

### Performans Metrikleri

| Metrik | Sonuç |
|---|---:|
| Intent Accuracy | %100 |
| Parameter Accuracy | %60 |
| Tool Accuracy | %60 |
| Task Success Rate | %80 |
| Average Response Time | 6,880 saniye |
| Order Error Rate | %42,86 |

### Sonuçların Değerlendirilmesi

- Niyet doğruluğu, değerlendirilebilir 17 senaryo üzerinden
  Agent davranışlarının manuel incelenmesiyle hesaplanmıştır.
- Parametre ve araç doğruluğu, önceden tanımlanan beklenen
  araçlar ve parametreler üzerinden otomatik hesaplanmıştır.
- 20 senaryonun 16'sı kullanıcı görevini başarıyla tamamlamıştır.
- Üç senaryoda Gemini API kota veya hız sınırı hatası alınmıştır.
- API hataları hariç görev başarı oranı %94,12'dir.
- Türkçe karakter farklılığı bir ürün arama hatasına neden olmuştur.
- Bazı senaryolarda Agent doğru sonuca ulaşmasına rağmen
  beklenen MCP aracını kullanmamıştır.
- 20 senaryonun tamamında veritabanı kontrolleri başarılıdır.

Sipariş hata oranı yalnızca yanlış sipariş oluşturulmasını değil,
beklenen doğrulama aracının kullanılmamasını ve ilgili işlem
hatalarını da kapsamaktadır.

### Değerlendirmeyi Yeniden Çalıştırma

```powershell
.\.venv\Scripts\python.exe -m evaluation.runner
```

Belirli senaryoları çalıştırmak için:

```powershell
.\.venv\Scripts\python.exe -m evaluation.runner --scenarios T01 T05
```

Sonuçları kaydetmek için:

```powershell
.\.venv\Scripts\python.exe -m evaluation.runner --save
```

--save parametresi mevcut sonuç dosyalarının üzerine yazar.
Niyet doğruluğu ve görev başarısı alanları yeniden manuel
olarak değerlendirilmelidir.

Sonuç dosyaları:

- evaluation/results.csv
- evaluation/run_details.json

## Ekip Görevleri

- Bensu: Backend, SQLite ve MCP Server
- Damla: AI Agent, NLP ve MCP Client
- Barışay: Arayüz, test ve performans değerlendirmesi