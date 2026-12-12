# mcp-inventory-agent
MCP Tabanlı Akıllı Stok ve Sipariş Yönetim Ajanı
# MCP Tabanlı Akıllı Stok ve Sipariş Yönetim Ajanı

BYM452 - Doğal Dil İşleme Projesi

## Projenin Amacı

MCP tabanlı bir AI Agent ile ürün arama, stok kontrolü,
tedarikçi karşılaştırma ve sipariş yönetimi gerçekleştirmek.

## Teknolojiler

- Python 3.11
- SQLite
- FastMCP (MCP 1.x)
- Pytest

## Kurulum

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Veri Tabanını Hazırlama

```powershell
.\.venv\Scripts\python.exe -m server.seed_data
```

## MCP Server Başlatma

```powershell
.\.venv\Scripts\python.exe -m server.mcp_server
```

Sunucu stdio transport kullanmaktadır.

## MCP Araçları

| Araç | Açıklama |
|---|---|
| search_products | Ürün arama |
| find_alternatives | Alternatif ürün bulma |
| check_stock | Stok kontrolü |
| get_critical_stock | Kritik stok listesi |
| get_supplier_offers | Tedarikçi teklifleri |
| validate_order_plan | Sipariş planı doğrulama |
| create_order | Onaylı sipariş oluşturma |
| get_order_status | Sipariş durumu sorgulama |

## Testler

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## AI Agent ve NLP

- Google Gemini LLM entegrasyonu
- Dinamik MCP araç keşfi ve araç seçimi
- Çok adımlı görev gerçekleştirme
- Konuşma hafızası ve bağlam yönetimi
- Parametre doğrulama ve hata yönetimi
- Sipariş planlama ve kullanıcı onayı
- Tekrarlanan siparişlerin engellenmesi

## AI Agent Kurulumu

.env.example dosyasından .env dosyası oluşturulur.
Gemini API anahtarı .env dosyasına eklenir.

## AI Agent Başlatma

```cmd
python -m agent.agent
```

MCP Server, agent tarafından otomatik başlatılır.

## Örnek Kullanıcı İstekleri

- Depomuzda kaç adet laptop var?
- Kritik stoktaki ürünleri listele.
- Bu ürünün tedarikçileri kimler?
- 2 adet laptop sipariş etmek istiyorum.
  Bütçem 50000 TL, teslimat en fazla 5 gün.
- ONAYLA
- IPTAL

## Arayüz Entegrasyonu

```python
import asyncio
from agent.agent import run_agent
from agent.state import AgentState

state = AgentState()
response = asyncio.run(run_agent("Laptop stok durumu nedir?", state))
print(response)
```

Konuşma hafızasının korunması için her kullanıcı
oturumunda aynı AgentState nesnesi kullanılmalıdır.

## Test Sonuçları

- Backend ve MCP testleri: 12 başarılı
- AI Agent testleri: 8 başarılı
- Toplam: 20 başarılı test

## Ekip Görevleri

- Bensu: Backend, SQLite ve MCP Server
- Damla: AI Agent, NLP ve MCP Client
- Barışay: Arayüz, test ve performans değerlendirmesi