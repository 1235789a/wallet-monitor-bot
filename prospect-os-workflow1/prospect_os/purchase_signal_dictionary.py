"""Multilingual research hints. A phrase match never enters the evidence score."""

from __future__ import annotations

import re
import unicodedata

# Add a language or vertical here without changing evidence or scoring rules.
DICTIONARY = {
    "en": {
        "common": {
            "active_procurement": ("request for proposals", "seeking a marketing agency", "marketing tender"),
            "founder_acquisition_problem": ("struggling to acquire customers", "need more qualified leads"),
            "acquisition_hiring": ("growth marketer", "demand generation", "customer acquisition lead"),
            "observed_paid_ad": ("sponsored ad", "ads transparency center", "ad library"),
            "documented_marketing_budget": ("allocated marketing budget", "paid media budget"),
            "documented_marketing_spend": ("ad spend", "marketing expenditure"),
            "market_expansion": ("entering the market", "launching in", "expanding to"),
            "product_launch": ("now generally available", "introducing our", "official launch"),
            "external_marketing_purchase": ("looking for a marketing partner", "external marketing agency"),
            "commercial_partnership_request": ("seeking distribution partners", "looking for reseller partners"),
            "incumbent_provider": ("agency of record", "our marketing agency"),
            "no_acquisition_budget": ("no marketing budget", "freeze on marketing spend"),
            "insourcing_only": ("marketing in-house only",),
        },
        "ai_software_b2b_agency": {
            "acquisition_hiring": ("founding growth", "pipeline generation"),
            "product_launch": ("enterprise general availability",),
        },
        "web3_blockchain": {
            "market_expansion": ("expanding our institutional offering",),
            "product_launch": ("mainnet launch",),
        },
        "independent_retail": {
            "market_expansion": ("second location opens", "new store opening"),
            "external_marketing_purchase": ("looking for a local marketing agency",),
        },
    },
    "ru": {
        "common": {
            "active_procurement": ("тендер на маркетинговые услуги", "ищем маркетинговое агентство"),
            "founder_acquisition_problem": ("проблемы с привлечением клиентов", "нужно больше заявок"),
            "acquisition_hiring": ("менеджер по привлечению клиентов", "маркетолог по росту", "лидогенерация"),
            "observed_paid_ad": ("рекламная кампания", "библиотека рекламы"),
            "documented_marketing_budget": ("выделен бюджет на маркетинг", "рекламный бюджет"),
            "documented_marketing_spend": ("расходы на рекламу",),
            "market_expansion": ("выходим на новый рынок", "открываем филиал"),
            "product_launch": ("запуск нового продукта", "запустили сервис"),
            "external_marketing_purchase": ("ищем подрядчика по маркетингу", "внешнее агентство"),
            "commercial_partnership_request": ("ищем партнёров по дистрибуции",),
            "incumbent_provider": ("наше маркетинговое агентство",),
            "no_acquisition_budget": ("нет бюджета на маркетинг",),
            "insourcing_only": ("маркетинг только своими силами",),
        },
        "ai_software_b2b_agency": {"acquisition_hiring": ("руководитель генерации спроса",)},
        "web3_blockchain": {"product_launch": ("запуск основной сети", "запуск мейннета")},
        "independent_retail": {"market_expansion": ("открываем второй магазин", "открытие новой точки")},
    },
}


def signal_hints(text: str, language: str, vertical: str) -> list[str]:
    vocab = DICTIONARY.get(language.casefold().split("-")[0], {})
    normalized = " ".join(unicodedata.normalize("NFKC", text).casefold().replace("ё", "е").split())
    return sorted({
        kind
        for group in ("common", vertical)
        for kind, phrases in vocab.get(group, {}).items()
        if any(re.search(r"(?<!\w)" + re.escape(phrase.replace("ё", "е")) + r"(?!\w)", normalized)
               for phrase in phrases)
    })
