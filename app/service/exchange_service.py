from decimal import Decimal
from typing import Dict, Tuple

import aiohttp
import requests

import requests

from app.enum import CurrencyEnum

# Словарь с резервными курсами валют (используется когда внешний API недоступен)
# Ключ - кортеж из двух валют (базовая валюта, целевая валюта)
# Значение - курс обмена
FALLBACK_RATES: Dict[Tuple[str, str], Decimal] = {
    (CurrencyEnum.USD, CurrencyEnum.RUB): Decimal(str(95.0)),  # Курс обмена USD->RUB
    (CurrencyEnum.USD, CurrencyEnum.EUR): Decimal(str(0.92)),  # Курс обмена USD->EUR
    (CurrencyEnum.EUR, CurrencyEnum.RUB): Decimal(str(103.26)),  # Курс обмена EUR->RUB
    (CurrencyEnum.RUB, CurrencyEnum.USD): Decimal(str(0.0105)),  # Курс обмена RUB->USD
    (CurrencyEnum.EUR, CurrencyEnum.USD): Decimal(str(1.087)),  # Курс обмена EUR->USD
    (CurrencyEnum.RUB, CurrencyEnum.EUR): Decimal(str(0.0097)),  # Курс обмена RUB->EUR
}


async def get_exchange_rate(base: CurrencyEnum, target: CurrencyEnum) -> Decimal:
    """
    Получает курс обмена между двумя валютами
    
    Args:
        base: Базовая валюта (из которой конвертируем)
        target: Целевая валюта (в которую конвертируем)
        
    Returns:
        Курс обмена (сколько единиц целевой валюты за одну единицу базовой)
        Если курс не найден - возвращает 1 (без конвертации)
    """
    # Ищем курс в словаре резервных курсов
    # Если курс не найден - возвращаем 1 (без конвертации)

    url = f"https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/{base}.json"

    timeout = aiohttp.ClientTimeout(total=5)  # Устанавливаем таймаут на 5 секунд

    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as response:
                response.raise_for_status()  # Проверяем успешность запроса
                data = await response.json()
                rate = data.get(base.value, {}).get(target.value)
                if rate is not None and isinstance(rate, (float, int)):
                    return Decimal(rate)
                raise KeyError(f"Exchange rate for {base} to {target} not found in API response.")
    except Exception:
        return FALLBACK_RATES.get((base, target), Decimal(1))