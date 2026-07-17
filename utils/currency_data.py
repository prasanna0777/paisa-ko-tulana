# utils/currency_data.py

CURRENCY_MAP = {
    'USD': {
        'name': 'US Dollar',
        'flag': '🇺🇸',
        'symbol': '$',
        'country': 'United States',
        'central_bank': 'Federal Reserve System (Fed)',
        'facts': 'The US Dollar is the world\'s primary reserve currency. It is used in over 85% of foreign exchange transactions globally.'
    },
    'EUR': {
        'name': 'Euro',
        'flag': '🇪🇺',
        'symbol': '€',
        'country': 'Eurozone',
        'central_bank': 'European Central Bank (ECB)',
        'facts': 'The Euro is the official currency of 20 of the 27 member states of the European Union, representing over 340 million people.'
    },
    'GBP': {
        'name': 'British Pound',
        'flag': '🇬🇧',
        'symbol': '£',
        'country': 'United Kingdom',
        'central_bank': 'Bank of England (BoE)',
        'facts': 'The British Pound Sterling is the oldest currency in continuous use that is still in circulation today.'
    },
    'JPY': {
        'name': 'Japanese Yen',
        'flag': '🇯🇵',
        'symbol': '¥',
        'country': 'Japan',
        'central_bank': 'Bank of Japan (BoJ)',
        'facts': 'The Yen is widely used as a safe-haven asset. The Bank of Japan has historically experimented with negative interest rates.'
    },
    'AUD': {
        'name': 'Australian Dollar',
        'flag': '🇦🇺',
        'symbol': 'A$',
        'country': 'Australia',
        'central_bank': 'Reserve Bank of Australia (RBA)',
        'facts': 'Australia was the first country to issue banknotes made entirely from polymer plastics, starting in 1988.'
    },
    'CAD': {
        'name': 'Canadian Dollar',
        'flag': '🇨🇦',
        'symbol': 'C$',
        'country': 'Canada',
        'central_bank': 'Bank of Canada (BoC)',
        'facts': 'Canadian 1-dollar and 2-dollar coins are affectionately known as "loonies" and "toonies" due to the loon bird image.'
    },
    'CHF': {
        'name': 'Swiss Franc',
        'flag': '🇨🇭',
        'symbol': 'CHF',
        'country': 'Switzerland',
        'central_bank': 'Swiss National Bank (SNB)',
        'facts': 'The Swiss Franc is considered one of the safest financial assets globally due to Switzerland\'s neutrality and economic stability.'
    },
    'CNY': {
        'name': 'Chinese Yuan',
        'flag': '🇨🇳',
        'symbol': '¥',
        'country': 'China',
        'central_bank': 'People\'s Bank of China (PBOC)',
        'facts': 'The currency\'s official name is Renminbi ("people\'s currency"), while the Yuan is the basic unit of account.'
    },
    'INR': {
        'name': 'Indian Rupee',
        'flag': '🇮🇳',
        'symbol': '₹',
        'country': 'India',
        'central_bank': 'Reserve Bank of India (RBI)',
        'facts': 'The current rupee symbol (₹) was adopted in 2010. It blends the Devnagari "Ra" and Roman capital letter "R".'
    },
    'NPR': {
        'name': 'Nepalese Rupee',
        'flag': '🇳🇵',
        'symbol': '₨',
        'country': 'Nepal',
        'central_bank': 'Nepal Rastra Bank (NRB)',
        'facts': 'The Nepalese Rupee has been pegged at a fixed exchange rate of 1.6 to the Indian Rupee (INR) since 1993.'
    },
    'PKR': {
        'name': 'Pakistani Rupee',
        'flag': '🇵🇰',
        'symbol': '₨',
        'country': 'Pakistan',
        'central_bank': 'State Bank of Pakistan (SBP)',
        'facts': 'Following independence in 1947, Pakistan initially used British Indian Rupee notes stamped with "Government of Pakistan".'
    },
    'BDT': {
        'name': 'Bangladeshi Taka',
        'flag': '🇧🇩',
        'symbol': '৳',
        'country': 'Bangladesh',
        'central_bank': 'Bangladesh Bank',
        'facts': 'The Bangladeshi currency is called the Taka. Bangladesh Bank issued its first banknote in 1972, shortly after independence.'
    },
    'AED': {
        'name': 'UAE Dirham',
        'flag': '🇦🇪',
        'symbol': 'د.إ',
        'country': 'United Arab Emirates',
        'central_bank': 'Central Bank of the UAE',
        'facts': 'The United Arab Emirates Dirham has been pegged to the US Dollar at a rate of 3.6725 since 1997.'
    },
    'SAR': {
        'name': 'Saudi Riyal',
        'flag': '🇸🇦',
        'symbol': 'ر.س',
        'country': 'Saudi Arabia',
        'central_bank': 'Saudi Central Bank (SAMA)',
        'facts': 'The Saudi Riyal is pegged to the US Dollar at a fixed rate of 3.75 SAR to 1 USD, which stabilizes imports and oil revenues.'
    },
    'QAR': {
        'name': 'Qatari Riyal',
        'flag': '🇶🇦',
        'symbol': 'ر.ق',
        'country': 'Qatar',
        'central_bank': 'Qatar Central Bank',
        'facts': 'The Qatari Riyal is pegged to the US Dollar at 1 USD = 3.64 QAR. Qatar is one of the world\'s leading exporters of liquefied natural gas.'
    },
    'KWD': {
        'name': 'Kuwaiti Dinar',
        'flag': '🇰🇼',
        'symbol': 'د.ك',
        'country': 'Kuwait',
        'central_bank': 'Central Bank of Kuwait',
        'facts': 'The Kuwaiti Dinar is the most valuable currency in the world. It was introduced in 1961 to replace the Gulf Rupee.'
    },
    'THB': {
        'name': 'Thai Baht',
        'flag': '🇹🇭',
        'symbol': '฿',
        'country': 'Thailand',
        'central_bank': 'Bank of Thailand',
        'facts': 'Thai Baht banknotes feature images of the King of Thailand. Defacing or stepping on them is illegal under lèse-majesté laws.'
    },
    'MYR': {
        'name': 'Malaysian Ringgit',
        'flag': '🇲🇾',
        'symbol': 'RM',
        'country': 'Malaysia',
        'central_bank': 'Bank Negara Malaysia',
        'facts': 'The word Ringgit means "jagged" in Malay, referring to the serrated edges of historical Spanish silver dollars.'
    },
    'SGD': {
        'name': 'Singapore Dollar',
        'flag': '🇸🇬',
        'symbol': 'S$',
        'country': 'Singapore',
        'central_bank': 'Monetary Authority of Singapore (MAS)',
        'facts': 'By agreement, the Singapore Dollar is interchangeable with the Brunei Dollar at par, and is accepted in both nations.'
    },
    'KRW': {
        'name': 'South Korean Won',
        'flag': '🇰🇷',
        'symbol': '₩',
        'country': 'South Korea',
        'central_bank': 'Bank of Korea',
        'facts': 'South Korea has transitioned rapidly to a cashless society, and the Bank of Korea has considered coinless operations.'
    },
    'RUB': {
        'name': 'Russian Ruble',
        'flag': '🇷🇺',
        'symbol': '₽',
        'country': 'Russia',
        'central_bank': 'Central Bank of the Russian Federation',
        'facts': 'The Ruble is one of the world\'s oldest national currencies, second only to the British Pound Sterling.'
    },
    'TRY': {
        'name': 'Turkish Lira',
        'flag': '🇹🇷',
        'symbol': '₺',
        'country': 'Turkey',
        'central_bank': 'Central Bank of the Republic of Turkey',
        'facts': 'In 2005, Turkey dropped six zeros from the currency, renaming it the New Turkish Lira, which later reverted to Turkish Lira.'
    },
    'ZAR': {
        'name': 'South African Rand',
        'flag': '🇿🇦',
        'symbol': 'R',
        'country': 'South Africa',
        'central_bank': 'South African Reserve Bank',
        'facts': 'The Rand was introduced in 1961, replacing the South African Pound when the country became a republic.'
    },
    'BRL': {
        'name': 'Brazilian Real',
        'flag': '🇧🇷',
        'symbol': 'R$',
        'country': 'Brazil',
        'central_bank': 'Central Bank of Brazil',
        'facts': 'The modern Real was introduced in 1994 to curb years of hyperinflation as part of the successful "Plano Real".'
    },
    'MXN': {
        'name': 'Mexican Peso',
        'flag': '🇲🇽',
        'symbol': '$',
        'country': 'Mexico',
        'central_bank': 'Bank of Mexico',
        'facts': 'The Mexican Peso is the most traded currency in Latin America. The "$" sign originally originated from the Spanish-Mexican peso.'
    },
    'NZD': {
        'name': 'New Zealand Dollar',
        'flag': '🇳🇿',
        'symbol': 'NZ$',
        'country': 'New Zealand',
        'central_bank': 'Reserve Bank of New Zealand',
        'facts': 'Often called the "Kiwi" dollar because of the kiwi bird depicted on its $1 coin. It is one of the top 10 most traded currencies.'
    },
    'HKD': {
        'name': 'Hong Kong Dollar',
        'flag': '🇭🇰',
        'symbol': 'HK$',
        'country': 'Hong Kong',
        'central_bank': 'Hong Kong Monetary Authority',
        'facts': 'The HKD is pegged to the USD within a tight band. Three commercial banks are authorized to issue banknotes.'
    },
    'SEK': {
        'name': 'Swedish Krona',
        'flag': '🇸🇪',
        'symbol': 'kr',
        'country': 'Sweden',
        'central_bank': 'Sveriges Riksbank',
        'facts': 'Sveriges Riksbank, founded in 1668, is the oldest central bank in the world.'
    },
    'NOK': {
        'name': 'Norwegian Krone',
        'flag': '🇳🇴',
        'symbol': 'kr',
        'country': 'Norway',
        'central_bank': 'Norges Bank',
        'facts': 'The value of the Krone is heavily influenced by the price of crude oil, as Norway is a major petroleum exporter.'
    },
    'DKK': {
        'name': 'Danish Krone',
        'flag': '🇩🇰',
        'symbol': 'kr',
        'country': 'Denmark',
        'central_bank': 'Danmarks Nationalbank',
        'facts': 'The Danish Krone is pegged to the Euro through the European Exchange Rate Mechanism (ERM II).'
    },
    'ILS': {
        'name': 'Israeli New Shekel',
        'flag': '🇮🇱',
        'symbol': '₪',
        'country': 'Israel',
        'central_bank': 'Bank of Israel',
        'facts': 'The New Shekel symbol is a combination of the Hebrew letters Shin (ש) and Het (ח), the first letters of "shekel" and "hadash" (new).'
    },
    'IDR': {
        'name': 'Indonesian Rupiah',
        'flag': '🇮🇩',
        'symbol': 'Rp',
        'country': 'Indonesia',
        'central_bank': 'Bank Indonesia',
        'facts': 'The name Rupiah is derived from the Sanskrit word "rupyakam", meaning silver.'
    },
    'MYR': {
        'name': 'Malaysian Ringgit',
        'flag': '🇲🇾',
        'symbol': 'RM',
        'country': 'Malaysia',
        'central_bank': 'Bank Negara Malaysia',
        'facts': 'The word Ringgit means "jagged" in Malay, referring to the serrated edges of silver Spanish dollars.'
    },
    'PHP': {
        'name': 'Philippine Peso',
        'flag': '🇵🇭',
        'symbol': '₱',
        'country': 'Philippines',
        'central_bank': 'Bangko Sentral ng Pilipinas',
        'facts': 'The Philippine Peso is printed on a unique paper blend of cotton and Abaca, a native plant related to the banana.'
    },
    'PLN': {
        'name': 'Polish Zloty',
        'flag': '🇵🇱',
        'symbol': 'zł',
        'country': 'Poland',
        'central_bank': 'National Bank of Poland',
        'facts': 'The word "Zloty" literally means "golden" in Polish, referencing historical gold coins.'
    },
    'TRY': {
        'name': 'Turkish Lira',
        'flag': '🇹🇷',
        'symbol': '₺',
        'country': 'Turkey',
        'central_bank': 'Central Bank of the Republic of Turkey',
        'facts': 'The Lira symbol is a combination of the letter L and two parallel lines representing the anchor, signifying safety.'
    },
}

def get_currency_info(code):
    """
    Returns currency meta information.
    If not in the pre-defined map, returns dynamically generated default metadata.
    """
    code = code.upper()
    if code in CURRENCY_MAP:
        info = CURRENCY_MAP[code].copy()
        info['code'] = code
        return info
        
    # Dynamic fallback for unspecified currencies
    return {
        'code': code,
        'name': f'{code} Currency',
        'flag': '🌐',
        'symbol': code,
        'country': 'Global / Unknown',
        'central_bank': 'Central Bank',
        'facts': f'The currency code {code} is supported by our live exchange rate provider. It is updated in real-time.'
    }
