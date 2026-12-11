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

## Ekip Görevleri

- Bensu: Backend, SQLite ve MCP Server
- Damla: AI Agent, NLP ve MCP Client
- Barışay: Arayüz, test ve performans değerlendirmesi