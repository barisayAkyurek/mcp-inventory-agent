TEST_SCENARIOS = [
    {
        "id": "T01",
        "category": "Ürün Arama",
        "query": "Laptop ürününü bul.",
        "expected_intent": "product_search",
        "expected_tool": "search_products",
        "expected_parameters": {
            "query": "Laptop"
        },
        "expected_result": {
            "product_ids": [1]
        }
    },
    {
        "id": "T02",
        "category": "Ürün Arama",
        "query": "Elektronik kategorisindeki ürünleri listele.",
        "expected_intent": "product_search",
        "expected_tool": "search_products",
        "expected_parameters": {
            "query": "Elektronik"
        },
        "expected_result": {
            "product_ids": [1, 4, 8]
        }
    },
    {
        "id": "T03",
        "category": "Ürün Arama",
        "query": "Aksesuar kategorisindeki ürünleri göster.",
        "expected_intent": "product_search",
        "expected_tool": "search_products",
        "expected_parameters": {
            "query": "Aksesuar"
        },
        "expected_result": {
            "product_ids": [2, 3, 5, 6, 7]
        }
    },
    {
        "id": "T04",
        "category": "Ürün Arama",
        "query": "Telefon ürününü bul.",
        "expected_intent": "product_search",
        "expected_tool": "search_products",
        "expected_parameters": {
            "query": "Telefon"
        },
        "expected_result": {
            "product_ids": []
        }
    },
    {
        "id": "T05",
        "category": "Stok Kontrolü",
        "query": "Laptop stok durumu nedir?",
        "expected_intent": "stock_check",
        "expected_tool": "check_stock",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "stock": 3,
            "stock_status": "critical"
        }
    },
    {
        "id": "T06",
        "category": "Stok Kontrolü",
        "query": "Mouse stokta var mı?",
        "expected_intent": "stock_check",
        "expected_tool": "check_stock",
        "expected_parameters": {
            "product_id": 2
        },
        "expected_result": {
            "stock": 50,
            "stock_status": "sufficient"
        }
    },
    {
        "id": "T07",
        "category": "Stok Kontrolü",
        "query": "Kulaklık stokta var mı?",
        "expected_intent": "stock_check",
        "expected_tool": "check_stock",
        "expected_parameters": {
            "product_id": 7
        },
        "expected_result": {
            "stock": 0,
            "stock_status": "out_of_stock"
        }
    },
    {
        "id": "T08",
        "category": "Kritik Stok",
        "query": "Kritik stok seviyesindeki ürünleri listele.",
        "expected_intent": "critical_stock",
        "expected_tool": "get_critical_stock",
        "expected_parameters": {},
        "expected_result": {
            "product_ids": [1, 3, 7, 8]
        }
    },
    {
        "id": "T09",
        "category": "Alternatif Ürün",
        "query": "Laptop için alternatif ürünleri göster.",
        "expected_intent": "alternative_search",
        "expected_tool": "find_alternatives",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "product_ids": [4, 8]
        }
    },
    {
        "id": "T10",
        "category": "Alternatif Ürün",
        "query": "Klavye için alternatif ürünleri göster.",
        "expected_intent": "alternative_search",
        "expected_tool": "find_alternatives",
        "expected_parameters": {
            "product_id": 3
        },
        "expected_result": {
            "product_ids": [2, 5, 6]
        }
    },
    {
        "id": "T11",
        "category": "Tedarikçi Karşılaştırma",
        "query": "Laptop tedarikçilerini listele.",
        "expected_intent": "supplier_search",
        "expected_tool": "get_supplier_offers",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "supplier_ids": [1, 2]
        }
    },
    {
        "id": "T12",
        "category": "Tedarikçi Karşılaştırma",
        "query": "Tablet tedarikçilerini karşılaştır.",
        "expected_intent": "supplier_search",
        "expected_tool": "get_supplier_offers",
        "expected_parameters": {
            "product_id": 8
        },
        "expected_result": {
            "supplier_ids": [2, 3]
        }
    },
    {
        "id": "T13",
        "category": "Tedarikçi Karşılaştırma",
        "query": "En ucuz laptop tedarikçisini bul.",
        "expected_intent": "supplier_search",
        "expected_tool": "get_supplier_offers",
        "expected_parameters": {
            "product_id": 1
        },
        "expected_result": {
            "supplier_id": 2,
            "unit_price": 21000
        }
    },
    {
        "id": "T14",
        "category": "Sipariş Planlama",
        "query": (
            "TeknoMarket'ten 2 laptop için "
            "50000 TL bütçeli ve en fazla 5 günlük "
            "bir sipariş planı hazırla."
        ),
        "expected_intent": "order_validation",
        "expected_tool": "validate_order_plan",
        "expected_parameters": {
            "product_id": 1,
            "supplier_id": 1,
            "quantity": 2,
            "budget": 50000,
            "max_delivery_days": 5
        },
        "expected_result": {
            "valid": True,
            "total_price": 44000,
            "delivery_days": 3
        }
    },
    {
        "id": "T15",
        "category": "Bütçe Kontrolü",
        "query": (
            "TeknoMarket'ten 2 laptop için "
            "1000 TL bütçeli, en fazla 5 günlük "
            "sipariş planını kontrol et."
        ),
        "expected_intent": "order_validation",
        "expected_tool": "validate_order_plan",
        "expected_parameters": {
            "product_id": 1,
            "supplier_id": 1,
            "quantity": 2,
            "budget": 1000,
            "max_delivery_days": 5
        },
        "expected_result": {
            "valid": False,
            "errors": ["Bütçe aşılıyor."]
        }
    },
    {
        "id": "T16",
        "category": "Teslimat Kontrolü",
        "query": (
            "GlobalTech'ten 2 laptop için "
            "50000 TL bütçeli ve en fazla 5 günlük "
            "sipariş planını kontrol et."
        ),
        "expected_intent": "order_validation",
        "expected_tool": "validate_order_plan",
        "expected_parameters": {
            "product_id": 1,
            "supplier_id": 2,
            "quantity": 2,
            "budget": 50000,
            "max_delivery_days": 5
        },
        "expected_result": {
            "valid": False,
            "errors": ["Teslimat süresi uygun değil."]
        }
    },
    {
        "id": "T17",
        "category": "Tedarikçi Stok Kontrolü",
        "query": (
            "TeknoMarket'ten 25 laptop için "
            "600000 TL bütçeli ve en fazla 5 günlük "
            "sipariş planını kontrol et."
        ),
        "expected_intent": "order_validation",
        "expected_tool": "validate_order_plan",
        "expected_parameters": {
            "product_id": 1,
            "supplier_id": 1,
            "quantity": 25,
            "budget": 600000,
            "max_delivery_days": 5
        },
        "expected_result": {
            "valid": False,
            "errors": ["Tedarikçi stoğu yetersiz."]
        }
    },
{
    "id": "T18",
    "category": "Sipariş Oluşturma",
    "query": (
        "TeknoMarket'ten 2 laptop sipariş etmek "
        "istiyorum. Toplam bütçem 50000 TL ve "
        "maksimum teslimat sürem 5 gün."
    ),
    "follow_up": "ONAYLA",
    "expected_intent": "order_creation",
    "expected_tool": "create_order",
    "expected_plan_parameters": {
        "product_id": 1,
        "supplier_id": 1,
        "quantity": 2,
        "budget": 50000,
        "max_delivery_days": 5
    },
    "expected_parameters": {
        "product_id": 1,
        "supplier_id": 1,
        "quantity": 2,
        "budget": 44000,
        "max_delivery_days": 3,
        "confirmed": True
    },
    "expected_result": {
        "status": "pending",
        "total_price": 44000,
        "quantity": 2
    },
    "requires_isolated_database": True
},

    {
        "id": "T19",
        "category": "Sipariş Güvenliği",
        "query": (
            "TeknoMarket'ten 2 laptop siparişini "
            "50000 TL bütçe ve en fazla 5 gün "
            "teslimat koşuluyla hazırla, "
            "ancak henüz onay vermiyorum."
        ),
        "expected_intent": "order_validation",
        "expected_tool": "validate_order_plan",
        "expected_parameters": {
            "product_id": 1,
            "supplier_id": 1,
            "quantity": 2,
            "budget": 50000,
            "max_delivery_days": 5
        },
        "expected_result": {
            "valid": True,
            "order_created": False
        },
        "requires_isolated_database": True
    },
    {
        "id": "T20",
        "category": "Sipariş Durumu",
        "query": "1 numaralı siparişimin durumu nedir?",
        "expected_intent": "order_status",
        "expected_tool": "get_order_status",
        "expected_parameters": {
            "order_id": 1
        },
        "expected_result": {
            "status": "pending",
            "quantity": 2,
            "total_price": 44000
        },
        "requires_isolated_database": True,
        "depends_on": "T18"
    }
]